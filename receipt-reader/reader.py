"""Reads one receipt file into store, date, items, tax and total.

The flow for one receipt:
  1. Primary: Cole's fine-tuned vision model, running on llama-server on Cole's PC and reached over
     Tailscale (VLM_BASE_URL). The photo is shrunk first so it fits the model's context.
     Pass 1 runs at temperature 0.0; if that reply fails the checks, pass 2 runs at 0.2.
  2. Fallback: Haiku, used when Cole's PC cannot be reached, times out, or gives two bad replies.
     It uses the Anthropic key in the receipt-reader .env of the machine running the backend
     (only Cole's machine has one). Without a key, the receipt fails with a clear message.
  3. Every reply goes through the same check_reply (JSON shape and the arithmetic check) before it is used.

read_receipt is the only entry point the worker needs; nothing else here talks to a model.
"""

import base64
import json
import logging
import os
import re
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

# Defaults for the Haiku fallback. Effort is always sent on purpose, never left to the model's default.
DEFAULT_MODEL = "claude-haiku-5-5"
DEFAULT_EFFORT = "medium"
MAX_TOKENS = 64000  # long receipts need room; the SDK needs streaming for a limit this large

log = logging.getLogger("reader")

MONEY = re.compile(r"^\d{1,8}\.\d{2}$")
UNIT_PRICE = re.compile(r"^\d{1,8}\.\d{2,3}$")  # gas and weighed items can show 3 decimals
QUANTITY = re.compile(r"^\d{1,4}(\.\d{1,3})?$")
CENT = Decimal("0.01")

PROMPT = """Read this store receipt. Reply with JSON only, no other text, in exactly this shape:
{"store": string or null,
 "store_location": string or null,
 "receipt_date": "YYYY-MM-DD" or null,
 "items": [{"name": string, "quantity": "1", "unit_price": "0.00", "line_total": "0.00"}],
 "discounts": [{"name": string, "amount": "0.00"}],
 "fees": [{"name": string, "amount": "0.00"}],
 "tax": "0.00" or null,
 "tip": "0.00" or null,
 "total": "0.00" or null}
Rules:
- items: only the things bought, in the same order as on the receipt, every page.
- quantity is a string: a whole number like "2", or a decimal like "1.37" for weighed or pumped amounts. Use "1" when no quantity is shown.
- name is the item's name only. Leave out any product code, SKU or item number printed before it (write "SUMMER DRES", not "2457600 SUMMER DRES").
- unit_price is the price of one unit as printed (it may have 3 decimals, like "3.459"). line_total is the printed amount for that line.
- discounts: discount, coupon, savings and markdown lines, as positive amounts.
- fees: shipping, delivery, service, bag or deposit charges that are not items.
- tax is the total tax. tip is a tip or gratuity.
- total is the LAST figure that already includes tax and any tip. Never use a payment line (tendered, cash, change due, card or gift card charged, balance after a partial payment).
- Money is a string with two decimals, like "4.79". No currency signs, no minus signs.
- store_location is the street address or city line printed under the store name.
- Write receipt_date as YYYY-MM-DD whatever format the receipt uses.
- Use null for anything you cannot read. If this is not a receipt, reply {"not_a_receipt": true}."""

# Extra rules for the Haiku fallback ONLY: they cover deals, sale prices and savings lines that Haiku
# otherwise miscounts. The fine-tuned model on Cole's PC was trained on PROMPT exactly as above, so it never sees these.
HAIKU_RULES = """
Extra rules (these win if they disagree with a rule above):
- quantity times unit_price must equal line_total. For "2 @ 3.29" write quantity "2", unit_price "3.29", line_total "6.58".
- Deals that do not split evenly (like "2 FOR 5.00" or "3/$10"): quantity "1", unit_price and line_total both the amount charged for that line, and put the deal in the name, like "TORTILLA CHIPS (2 FOR 5.00)".
- Sale prices: use the price actually charged. If a line shows a regular price and a lower sale price, the sale price is the unit_price and line_total; do not also list the difference as a discount.
- A line with a minus amount (a coupon or markdown under an item) is a discount, never an item.
- discounts: only discount, coupon and markdown lines that are subtracted from the bill and are NOT already taken off an item's line_total, as positive amounts.
- Summary lines like "Total savings", "You saved", "Total discounts" or "Rewards" are information only. Never put them in discounts.
- If no items are listed (a card slip or a pay-at-pump slip), write one item named after the store, quantity "1", at the total minus tax.
- Before you answer, check: the line_totals minus discounts plus fees, tax and tip must equal total. If they do not, read the receipt again and fix the lines; do not change the printed total.
- The picture may be sideways or upside down; read it anyway and still reply with JSON only.
"""

HAIKU_PROMPT = PROMPT + "\n" + HAIKU_RULES.strip("\n")

# The primary fine-tuned model gets PROMPT untouched, in the same shape it was trained on.
VLM_PROMPT = PROMPT + "\n\nOCR text:\n(none)"

# Primary reader: Cole's fine-tuned model on llama-server on Cole's PC, reached over Tailscale through an
# OpenAI-compatible API. Any problem with it (PC off, timeout, bad reply twice) falls back to Haiku.
DEFAULT_VLM_BASE_URL = "https://coltonspc.tail13e8fe.ts.net/v1"  # used when VLM_BASE_URL is unset; set it empty to turn the primary off
NO_READER_MESSAGE = (
    "the primary VLM could not read this receipt and no Anthropic key is configured for the Haiku fallback "
    "(set RECEIPT_READER_API_KEY in the reader's .env)"
)
VLM_MAX_TOKENS = 2600
VLM_TEMPERATURES = (0.0, 0.2)  # pass 1 is deterministic; pass 2 (only after a bad reply) varies a little
VLM_TALL_SIDE = 1536           # longest side for tall receipts
VLM_NORMAL_SIDE = 1280         # longest side for everything else
VLM_TALL_RATIO = 1.5           # height / width at or above this counts as a tall receipt
VLM_JPEG_QUALITY = 90


class ReaderError(Exception):
    """The reply could not be used."""


def cents(text):
    return Decimal(text).quantize(CENT, rounding=ROUND_HALF_UP)


class Line(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    name: str = Field(min_length=1, max_length=255)
    quantity: str
    unit_price: str
    line_total: str

    @field_validator("quantity")
    @classmethod
    def quantity_ok(cls, value):
        if not QUANTITY.match(value) or Decimal(value) <= 0:
            raise ValueError("quantity must be a positive number string")
        return value

    @field_validator("unit_price")
    @classmethod
    def unit_ok(cls, value):
        if not UNIT_PRICE.match(value):
            raise ValueError("unit_price must be a decimal string like 4.79")
        return value

    @field_validator("line_total")
    @classmethod
    def total_ok(cls, value):
        if not MONEY.match(value):
            raise ValueError("line_total must be a decimal string like 4.79")
        return value

    @model_validator(mode="after")
    def line_matches(self):
        if cents(Decimal(self.unit_price) * Decimal(self.quantity)) != Decimal(self.line_total):
            raise ValueError("line_total is not quantity times unit_price")
        return self


class Charge(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    name: str = Field(min_length=1, max_length=255)
    amount: str

    @field_validator("amount")
    @classmethod
    def amount_ok(cls, value):
        if not MONEY.match(value):
            raise ValueError("amount must be a decimal string like 1.00")
        return value


class ReceiptData(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    store: str | None = Field(default=None, max_length=255)
    store_location: str | None = Field(default=None, max_length=255)
    receipt_date: str | None = None
    items: list[Line] = Field(min_length=1, max_length=300)
    discounts: list[Charge] = Field(default_factory=list)
    fees: list[Charge] = Field(default_factory=list)
    tax: str | None = None
    tip: str | None = None
    total: str | None = None

    @field_validator("receipt_date")
    @classmethod
    def real_date(cls, value):
        if value is None:
            return value
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", value):
            raise ValueError("receipt_date must be YYYY-MM-DD")
        date.fromisoformat(value)
        return value

    @field_validator("tax", "tip", "total")
    @classmethod
    def money_or_null(cls, value):
        if value is not None and not MONEY.match(value):
            raise ValueError("money must be a decimal string like 4.79")
        return value

    @model_validator(mode="after")
    def adds_up(self):
        # items minus discounts plus fees, tax and tip must equal the total
        if self.total is None:
            return self
        add = lambda values: sum((Decimal(v) for v in values), Decimal("0.00"))  # noqa: E731
        worked = (
            add(i.line_total for i in self.items)
            - add(d.amount for d in self.discounts)
            + add(f.amount for f in self.fees)
            + Decimal(self.tax or "0")
            + Decimal(self.tip or "0")
        )
        if worked != Decimal(self.total):
            raise ValueError("the lines do not add up to the total")
        return self


def check_reply(text):
    """Parses and checks one reply. Returns a plain dict or raises ReaderError."""
    cleaned = text.strip()
    # allow the JSON to come wrapped in a code fence
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ReaderError("reply was not JSON") from exc
    if isinstance(data, dict) and data.get("not_a_receipt") is True:
        raise ReaderError("not a receipt")
    try:
        receipt = ReceiptData.model_validate(data)
    except (ValidationError, ArithmeticError, ValueError) as exc:
        raise ReaderError("reply did not match the receipt shape or does not add up") from exc
    return receipt.model_dump()


def to_backend(found):
    """Only what the backend can store: store fields and items it accepts.

    The backend needs a whole quantity of at least 1, a 2 decimal unit price and an exact
    line total. A weighed or rounded line is stored as quantity 1 at its printed line total,
    with the amount kept in the name. Fees and discounts are stored as one sum each.
    """
    items = []
    for line in found["items"]:
        qty = Decimal(line["quantity"])
        unit = Decimal(line["unit_price"])
        total = Decimal(line["line_total"])
        exact = qty == qty.to_integral_value() and unit == unit.quantize(CENT) and qty * unit == total
        if exact:
            items.append({"name": line["name"], "quantity": int(qty), "unit_price": unit.quantize(CENT), "line_total": total})
        else:
            name = f"{line['name']} ({line['quantity']} @ {line['unit_price']})"[:255]
            items.append({"name": name, "quantity": 1, "unit_price": total, "line_total": total})
    return {
        "store": found["store"],
        "store_location": found["store_location"],
        "receipt_date": found["receipt_date"],
        "items": items,
        "subtotal": sum((i["line_total"] for i in items), Decimal("0.00")),
        "tax": _money(found.get("tax")),
        "tip": _money(found.get("tip")),
        "fees": _sum_charges(found.get("fees")),
        "discounts": _sum_charges(found.get("discounts")),
        "total": _money(found.get("total")),
    }


def _money(value):
    return Decimal(value) if value is not None else None


def _sum_charges(lines):
    """Adds up fee or discount lines. None when there are none."""
    if not lines:
        return None
    return sum((Decimal(c["amount"]) for c in lines), Decimal("0.00"))


def file_block(file_bytes, file_type):
    """The image or document block that goes before the text."""
    data = base64.standard_b64encode(file_bytes).decode("utf-8")
    if file_type == "pdf":
        return {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": data}}
    if file_type in ("jpg", "jpeg"):
        return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": data}}
    raise ReaderError("unsupported file type")


def request_for(model, file_bytes, file_type):
    # The Haiku fallback request. Effort is always sent: medium, with thinking off, because a thinking
    # reply is slower. No temperature is sent to Haiku.
    # RECEIPT_READER_EFFORT exists so one test run can use another level.
    # RECEIPT_READER_THINKING defaults to disabled. Any other value omits the field.
    effort = os.environ.get("RECEIPT_READER_EFFORT") or DEFAULT_EFFORT
    thinking = os.environ.get("RECEIPT_READER_THINKING", "disabled")
    request = {
        "model": model,
        "max_tokens": MAX_TOKENS,
        "output_config": {"effort": effort},
        "messages": [{
            "role": "user",
            "content": [file_block(file_bytes, file_type), {"type": "text", "text": HAIKU_PROMPT}],
        }],
    }
    if thinking == "disabled":
        request["thinking"] = {"type": "disabled"}
    return request


def ask_once(client, model, file_bytes, file_type):
    # streaming gives the whole answer at the end and avoids the SDK's limit on big non-streaming requests
    with client.messages.stream(**request_for(model, file_bytes, file_type)) as stream:
        response = stream.get_final_message()
    if response.stop_reason != "end_turn":
        raise ReaderError(f"reply stopped early ({response.stop_reason})")
    text = "".join(block.text for block in response.content if block.type == "text")
    return check_reply(text)


def read_receipt(file_bytes, file_type, client=None, model=None, vlm=None):
    """Returns {store, store_location, receipt_date, items, discounts, fees, tax, tip, total}.

    items are [{name, quantity, unit_price, line_total}] as printed. A bad reply is tried
    exactly once more. Raises ReaderError after that.
    """
    found, _ = read_receipt_with_source(file_bytes, file_type, client=client, model=model, vlm=vlm)
    return found


def read_receipt_with_source(file_bytes, file_type, client=None, model=None, vlm=None):
    """Same as read_receipt, plus who served it: "primary VLM", "Haiku fallback" or "Haiku".

    With a vlm client (from make_vlm_client) the fine-tuned model is tried first. PDFs always go
    to Haiku, because llama-server only takes pictures.
    """
    if vlm is not None and str(file_type).lower() in ("jpg", "jpeg"):
        try:
            return read_with_vlm(vlm, file_bytes), "primary VLM"
        except Exception as error:  # offline, timeout, or two bad replies: Haiku takes over
            if client is None and not os.environ.get("RECEIPT_READER_API_KEY"):
                raise ReaderError(NO_READER_MESSAGE) from error
            log.info("primary VLM failed (%s: %s), using the Haiku fallback", type(error).__name__, str(error)[:120])
    if client is None and not os.environ.get("RECEIPT_READER_API_KEY"):
        raise ReaderError(NO_READER_MESSAGE)  # a clear failure instead of stopping the whole worker
    found = read_with_haiku(file_bytes, file_type, client=client, model=model)
    return found, ("Haiku fallback" if vlm is not None else "Haiku")


def read_with_haiku(file_bytes, file_type, client=None, model=None):
    """The Haiku fallback: one try plus one retry after a bad reply."""
    if client is None:
        client = make_client()
    model = model or os.environ.get("RECEIPT_READER_MODEL") or DEFAULT_MODEL
    try:
        return ask_once(client, model, file_bytes, file_type)
    except ReaderError as error:
        log.info("bad reply (%s), trying once more", error)
        return ask_once(client, model, file_bytes, file_type)


def shrink_for_vlm(file_bytes):
    """A smaller JPEG copy for llama-server, so a 12 MP phone photo never overflows its context.

    Tall receipts keep up to 1536 px on the long side, others 1280 px. Pictures already small
    enough, or that cannot be decoded, are sent as they are. The stored picture is never changed.
    """
    import cv2
    import numpy as np

    image = cv2.imdecode(np.frombuffer(file_bytes, np.uint8), cv2.IMREAD_COLOR)  # applies the phone's EXIF turn
    if image is None:
        return file_bytes
    h, w = image.shape[:2]
    limit = VLM_TALL_SIDE if h / w >= VLM_TALL_RATIO else VLM_NORMAL_SIDE
    if max(h, w) <= limit:
        return file_bytes
    scale = limit / max(h, w)
    image = cv2.resize(image, (max(1, round(w * scale)), max(1, round(h * scale))), interpolation=cv2.INTER_AREA)
    ok, buffer = cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, VLM_JPEG_QUALITY])
    return buffer.tobytes() if ok else file_bytes


def vlm_request(model, image_bytes, temperature):
    """The OpenAI-style request for the fine-tuned model: the picture, then PROMPT + empty OCR text."""
    data = base64.standard_b64encode(image_bytes).decode("utf-8")
    return {
        "model": model,
        "temperature": temperature,
        "max_tokens": VLM_MAX_TOKENS,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{data}"}},
                {"type": "text", "text": VLM_PROMPT},
            ],
        }],
    }


def read_with_vlm(vlm, file_bytes):
    """Pass 1 at temperature 0.0; pass 2 at 0.2 only when pass 1's reply fails the checks."""
    image = shrink_for_vlm(file_bytes)
    model = os.environ.get("VLM_MODEL") or "receipt-reader"  # llama-server serves one model and ignores the name
    for number, temperature in enumerate(VLM_TEMPERATURES, start=1):
        response = vlm.chat.completions.create(**vlm_request(model, image, temperature))
        choice = response.choices[0]
        try:
            if choice.finish_reason != "stop":
                raise ReaderError(f"reply stopped early ({choice.finish_reason})")
            return check_reply(choice.message.content or "")
        except ReaderError as error:
            if number == len(VLM_TEMPERATURES):
                raise
            log.info("primary VLM bad reply (%s), pass 2 at temperature %s", error, VLM_TEMPERATURES[number])


def _vlm_base_url() -> str:
    """Cole's PC by default. On Render, an unset URL means Haiku only.

    Tailscale is not reachable from Render. An explicit VLM_BASE_URL still wins,
    including an empty one, which turns the primary reader off everywhere.
    """
    if "VLM_BASE_URL" in os.environ:
        return os.environ["VLM_BASE_URL"].strip()
    if os.environ.get("RENDER") == "true":
        return ""
    return DEFAULT_VLM_BASE_URL


def make_vlm_client() -> object | None:
    """The OpenAI-compatible client for the primary model, or None when that model is off.

    Locally the default is Cole's PC over Tailscale. On Render the default is off,
    so receipts go to the Haiku fallback. Set VLM_BASE_URL to choose an address,
    or set it empty to turn the primary off.

    Connect gives up after 2 seconds (PC off or Tailscale down), a read after 90, and nothing is
    retried, so the Haiku fallback starts quickly.
    """
    base_url = _vlm_base_url()
    if not base_url:
        return None
    from openai import OpenAI, Timeout  # Timeout is the SDK's own httpx Timeout class

    return OpenAI(
        base_url=base_url,
        api_key=os.environ.get("VLM_API_KEY") or "not-needed",  # llama-server needs no key unless started with --api-key
        timeout=Timeout(90.0, connect=2.0),  # 90 s: long receipts on Cole's PC (RTX 2060) can take 40+ s
        max_retries=0,
    )


def make_client():
    """Builds the API client with the key passed in directly."""
    key = os.environ.get("RECEIPT_READER_API_KEY")
    if not key:
        raise SystemExit("RECEIPT_READER_API_KEY is not set")
    import anthropic

    return anthropic.Anthropic(api_key=key)
