#!/usr/bin/env python3
"""Bitcoin Closing Price on 7 December.

Writes one Bitcoin price call for the Binance BTC/USDT daily close on
7 December 2026 (the Dec 7 candle, closing 2026-12-08 00:00 UTC) to
/output/entry.txt: one exact price plus one sentence of reasoning.

Market snapshot checked 2026-12-06 ~03:45 UTC, before the deadline:
  * BTC ~$44,246, recovering after a violent weekly flush (Dec 3 close
    $52,853 -> Dec 4 close $45,500 -> Dec 5 low $40,833).
  * The $42,000 low held on the week's heaviest selling volume and the
    bounce is grinding higher instead of breaking down.
Call: the bounce stalls just under the $45,500 Dec 4 close, the first
level sellers must defend: $45,214.
"""

import os
import re
import sys

# The call: one exact price (USD) for the Binance BTC/USDT daily close
# on 7 December 2026, plus one sentence of reasoning.
PRICE_USD = 45214
TARGET_DATE = "7 December 2026"
RESISTANCE_USD = 45500
HELD_LOW_USD = 42000


def build_entry_text() -> str:
    """Compose the entry: price line, then one sentence of reasoning."""
    price_line = f"${PRICE_USD:,} \u2014 Bitcoin's daily close on {TARGET_DATE}."
    reason = (
        f"The bounce from the week's flush stalls just under the "
        f"${RESISTANCE_USD:,} 4 December close, the first level sellers "
        f"defended after buyers held ${HELD_LOW_USD:,} on the heaviest volume."
    )
    return price_line + "\n" + reason + "\n"


def validate(text: str) -> None:
    """Gate check, mirroring the competition gate: 1-240 chars, UTF-8.

    Also enforces the entry shape: exactly one call price on the price
    line, the target date on the price line, and exactly one reasoning
    sentence naming real levels.
    """
    if not text.strip():
        raise ValueError("entry text is empty or only whitespace")
    if not (1 <= len(text) <= 240):
        raise ValueError(f"entry text is {len(text)} chars, must be 1-240")
    lines = text.strip().split("\n")
    if len(lines) != 2:
        raise ValueError(f"expected price line + one reason line, got {len(lines)}")
    price_line, reason = lines
    if TARGET_DATE not in price_line:
        raise ValueError("price line must name the target close date")
    call = re.findall(r"\$\d[\d,]*", price_line)
    if call != [f"${PRICE_USD:,}"]:
        raise ValueError(f"price line must carry exactly the call price, got {call}")
    if reason.count(".") != 1 or not reason.endswith("."):
        raise ValueError("reason must be exactly one sentence")
    if re.search(
        r"\b(range|between|roughly|around|about|maybe|could|might|possibly|"
        r"approximately)\b",
        text,
        re.IGNORECASE,
    ):
        raise ValueError("entry must not hedge with a range or approximation")
    # Deliberate to the dollar: a round-hundred call reads as a guess.
    if PRICE_USD % 100 == 0:
        raise ValueError("call price must not be a round hundred")
    # The reason must name at least one real level distinct from the call,
    # and at least one named level must sit near the call price, so the
    # number follows from the mechanism the sentence names.
    levels = [
        int(m.replace("$", "").replace(",", ""))
        for m in re.findall(r"\$\d[\d,]*", reason)
    ]
    if not levels or all(level == PRICE_USD for level in levels):
        raise ValueError("reason must name at least one level besides the call")
    if not any(abs(level - PRICE_USD) <= 0.05 * PRICE_USD for level in levels):
        raise ValueError("no named level sits near the call price")


def main() -> int:
    text = build_entry_text()
    validate(text)
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(text)
    # Read the file back and verify it byte-for-byte before reporting.
    with open(out_path, "r", encoding="utf-8") as fh:
        written = fh.read()
    if written != text:
        raise ValueError("written entry.txt differs from the validated text")
    print(text, end="")
    print(f"[{len(text)} chars -> {out_path}]")
    return 0


if __name__ == "__main__":
    sys.exit(main())
