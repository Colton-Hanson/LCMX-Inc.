"""Cleans a receipt photo before the model sees it: finds the paper, cuts away the table around it,
and turns it upright. NOT USED: worker.py has this step turned off, because on real photos it sometimes
cropped to a hand or the table. Kept in case it is improved later.

The stored picture is never changed. Only the copy sent to the model is cleaned.
Any doubt or error gives back the original bytes, so this step can never make things worse.
"""
import logging

import cv2
import numpy as np

log = logging.getLogger("reader")

WORK_SIDE = 1000          # the paper is found on a small copy, then mapped back to full size
MIN_PAPER = 0.15          # smaller than this share of the picture is not the receipt
MAX_PAPER = 0.93          # larger than this means the receipt already fills the picture
MIN_RESULT = 0.20         # the cleaned picture must keep at least this share of the area
MAX_DESKEW = 15           # degrees of text tilt we try to fix
JPEG_QUALITY = 92


def prepare_for_reader(data, file_type):
    """Returns (bytes, file_type) to send to the model. PDFs and anything unreadable come back unchanged."""
    if str(file_type).lower() not in ("jpg", "jpeg"):
        return data, file_type
    try:
        cleaned = clean_receipt_image(data)
    except Exception as error:  # never block a reading because of this step
        log.info("picture cleanup skipped (%s)", type(error).__name__)
        return data, file_type
    return (cleaned, "jpg") if cleaned is not None else (data, file_type)


def clean_receipt_image(data):
    """Crop to the paper, flatten the tilt, straighten the text. None means leave the picture alone."""
    # imdecode applies the phone's EXIF turn flag, so the picture is already the right way up
    image = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        return None
    changed = False
    found_paper = False
    quad = find_paper(image)
    if quad is not None:
        flat = warp(image, quad)
        if flat is not None and flat.shape[0] * flat.shape[1] >= MIN_RESULT * image.shape[0] * image.shape[1]:
            image, changed, found_paper = flat, True, True
    # Text tilt is only trusted after a clean crop, or when it is small. A busy photo (a hand, food) can fool it.
    angle = text_tilt(image)
    if abs(angle) >= 1.0 and (found_paper or abs(angle) <= 5):
        image, changed = rotate(image, angle), True
    if not changed:
        return None
    ok, buffer = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
    return buffer.tobytes() if ok else None


def find_paper(image):
    """Four corners of the receipt in full-size pixels, or None when the paper is not clearly there."""
    h, w = image.shape[:2]
    scale = min(1.0, WORK_SIDE / max(h, w))
    small = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA) if scale < 1 else image
    # a wide median blur wipes the thin printed lines, so only the paper against the table is left
    gray = cv2.medianBlur(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), 21)
    _, bright = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    area = small.shape[0] * small.shape[1]
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (15, 15))
    best, best_score = None, 0.0
    # paper is usually lighter than the table, but not always, so try both
    for mask in (bright, cv2.bitwise_not(bright)):
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            continue
        biggest = max(contours, key=cv2.contourArea)
        share = cv2.contourArea(biggest) / area
        if not (MIN_PAPER <= share <= MAX_PAPER):
            continue
        rect = cv2.minAreaRect(biggest)
        rect_area = rect[1][0] * rect[1][1]
        if rect_area <= 0:
            continue
        fill = cv2.contourArea(biggest) / rect_area  # close to 1 for a clean rectangle
        if fill > best_score and fill >= 0.8:
            hull = cv2.convexHull(biggest)
            approx = cv2.approxPolyDP(hull, 0.02 * cv2.arcLength(hull, True), True)
            box = approx.reshape(4, 2) if len(approx) == 4 else cv2.boxPoints(rect)
            best, best_score = box.astype("float32"), fill
    if best is None:
        return None
    return best / scale


def order_corners(points):
    """Top-left, top-right, bottom-right, bottom-left."""
    pts = np.asarray(points, dtype="float32")
    total, diff = pts.sum(axis=1), np.diff(pts, axis=1).ravel()
    return np.array([pts[np.argmin(total)], pts[np.argmin(diff)], pts[np.argmax(total)], pts[np.argmax(diff)]], dtype="float32")


def warp(image, quad):
    """Flattens the paper to a straight rectangle."""
    tl, tr, br, bl = order_corners(quad)
    width = int(round(max(np.linalg.norm(br - bl), np.linalg.norm(tr - tl))))
    height = int(round(max(np.linalg.norm(tr - br), np.linalg.norm(tl - bl))))
    if width < 150 or height < 150:
        return None
    target = np.array([[0, 0], [width - 1, 0], [width - 1, height - 1], [0, height - 1]], dtype="float32")
    matrix = cv2.getPerspectiveTransform(np.array([tl, tr, br, bl], dtype="float32"), target)
    return cv2.warpPerspective(image, matrix, (width, height), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def text_tilt(image):
    """Angle in degrees to turn the picture so the text lines run level. 0 when there is no clear answer."""
    h, w = image.shape[:2]
    scale = min(1.0, 800 / max(h, w))
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    if scale < 1:
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    ink = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 25, 15)
    if cv2.countNonZero(ink) < 200:
        return 0.0
    centre = (ink.shape[1] / 2, ink.shape[0] / 2)

    def sharpness(angle):
        turned = cv2.warpAffine(ink, cv2.getRotationMatrix2D(centre, angle, 1.0), (ink.shape[1], ink.shape[0]))
        return float(np.var(turned.sum(axis=1, dtype=np.float64)))

    angles = np.arange(-MAX_DESKEW, MAX_DESKEW + 0.01, 0.5)
    scores = [sharpness(a) for a in angles]
    best = int(np.argmax(scores))
    level = scores[int(np.argmin(np.abs(angles)))]
    if level <= 0 or scores[best] < level * 1.05:  # not clearly better than leaving it
        return 0.0
    return float(angles[best])


def rotate(image, angle):
    """Turns the picture by `angle` degrees and keeps all of it in view."""
    h, w = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    cos, sin = abs(matrix[0, 0]), abs(matrix[0, 1])
    new_w, new_h = int(h * sin + w * cos), int(h * cos + w * sin)
    matrix[0, 2] += new_w / 2 - w / 2
    matrix[1, 2] += new_h / 2 - h / 2
    return cv2.warpAffine(image, matrix, (new_w, new_h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
