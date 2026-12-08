"""The automatic crop and straighten step, tested on pictures drawn in the test."""
import cv2
import numpy as np
import pytest

import preprocess


def make_photo(angle=0, size=(900, 700), paper=(300, 560), dark_table=True, tint=None):
    """A table with a white receipt on it, turned by `angle`, with lines of 'text'."""
    table = (60, 70, 80) if dark_table else (200, 200, 200)  # light wood table
    image = np.full((size[1], size[0], 3), table, dtype=np.uint8)
    paper_img = np.full((paper[1], paper[0], 3), 250, dtype=np.uint8)
    for y in range(40, paper[1] - 40, 22):
        cv2.line(paper_img, (30, y), (paper[0] - 30, y), (20, 20, 20), 5)
    centre = (size[0] // 2, size[1] // 2)
    top_left = (centre[0] - paper[0] // 2, centre[1] - paper[1] // 2)
    image[top_left[1]:top_left[1] + paper[1], top_left[0]:top_left[0] + paper[0]] = paper_img
    matrix = cv2.getRotationMatrix2D(centre, angle, 1.0)
    return cv2.warpAffine(image, matrix, size, borderValue=table)


def jpg(image):
    ok, buffer = cv2.imencode(".jpg", image)
    assert ok
    return buffer.tobytes()


def decode(data):
    return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)


def test_crops_to_the_paper_and_levels_the_text():
    data, kind = preprocess.prepare_for_reader(jpg(make_photo(angle=18)), "jpg")
    out = decode(data)
    assert kind == "jpg"
    h, w = out.shape[:2]
    assert w < 450 and h < 700          # the table around the paper is gone
    assert h > w                        # still a tall receipt
    assert abs(preprocess.text_tilt(out)) < 1.5  # text lines run level


def test_works_on_a_light_table_too():
    data, _ = preprocess.prepare_for_reader(jpg(make_photo(angle=-12, dark_table=False)), "jpg")
    out = decode(data)
    assert out.shape[1] < 450


def test_a_receipt_that_fills_the_picture_is_only_leveled():
    tilted = make_photo(angle=8, size=(360, 600), paper=(360, 600))
    # draw the same text lines over the whole picture, then tilt it
    flat = np.full((600, 360, 3), 250, dtype=np.uint8)
    for y in range(30, 570, 22):
        cv2.line(flat, (20, y), (340, y), (20, 20, 20), 5)
    tilted = cv2.warpAffine(flat, cv2.getRotationMatrix2D((180, 300), 8, 1.0), (360, 600), borderValue=(250, 250, 250))
    data, _ = preprocess.prepare_for_reader(jpg(tilted), "jpg")
    assert abs(preprocess.text_tilt(decode(data))) < 1.5


def test_pdf_goes_through_unchanged():
    assert preprocess.prepare_for_reader(b"%PDF-1.4 fake", "pdf") == (b"%PDF-1.4 fake", "pdf")


def test_unreadable_bytes_come_back_unchanged():
    assert preprocess.prepare_for_reader(b"not a picture", "jpg") == (b"not a picture", "jpg")


def test_a_blank_picture_is_left_alone():
    blank = jpg(np.full((400, 300, 3), 240, dtype=np.uint8))
    assert preprocess.prepare_for_reader(blank, "jpg") == (blank, "jpg")


def test_an_error_inside_the_step_gives_back_the_original(monkeypatch):
    def boom(_):
        raise RuntimeError("x")
    monkeypatch.setattr(preprocess, "clean_receipt_image", boom)
    original = jpg(make_photo())
    assert preprocess.prepare_for_reader(original, "jpg") == (original, "jpg")


def test_corners_are_ordered_top_left_first():
    quad = preprocess.order_corners([[90, 90], [10, 10], [10, 90], [90, 10]])
    assert quad.tolist() == [[10, 10], [90, 10], [90, 90], [10, 90]]
