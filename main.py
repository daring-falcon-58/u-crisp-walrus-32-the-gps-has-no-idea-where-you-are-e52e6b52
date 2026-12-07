"""make.fun entry: The GPS Has No Idea Where You Are.

Writes exactly one joke — a single line spoken by a GPS unit to a driver
who is completely lost — to $MAKEFUN_OUTPUT_DIR/entry.txt (fallback
/output/entry.txt). The gate requires UTF-8 text of 1 to 200 characters.
"""

import hashlib
import os

ENTRY = "Your ETA is 6 minutes. I rounded down from 45. Rounding is a feature."

# sha256 of ENTRY encoded as UTF-8, no trailing newline (verified over four
# local runs, see SUBMIT-READY.md). The write-back check below refuses to
# finish if the bytes on disk ever differ from the line this file holds.
EXPECTED_SHA256 = "d5a4732d211448b3f3cd395702c2999306d5ed58b36f352989435bf401dd0c9a"

# Import-time gate: the sealed scorer only accepts 1-200 characters of
# non-whitespace UTF-8 text, a single spoken line.
if not (1 <= len(ENTRY) <= 200):
    raise ValueError(f"ENTRY must be 1-200 characters, got {len(ENTRY)}")
if ENTRY.strip() != ENTRY or not ENTRY.strip():
    raise ValueError("ENTRY must not be only whitespace or padded")
if "\n" in ENTRY or "\r" in ENTRY:
    raise ValueError("ENTRY must be a single line")
if any(ord(ch) < 32 for ch in ENTRY):
    raise ValueError("ENTRY must not contain control characters")
for banned in ("http://", "https://", "[", "]", "*", "#"):
    if banned in ENTRY:
        raise ValueError(f"ENTRY must not contain {banned!r}")


def main() -> None:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(ENTRY)
    # Write-back verification: the bytes on disk must be exactly the line
    # above, byte for byte. A mismatch means the output was corrupted or
    # the entry was edited without updating the digest — fail loudly.
    with open(path, "rb") as f:
        actual = hashlib.sha256(f.read()).hexdigest()
    if actual != EXPECTED_SHA256:
        raise OSError(
            f"entry.txt sha256 mismatch: wrote {actual}, "
            f"expected {EXPECTED_SHA256}"
        )


if __name__ == "__main__":
    main()
