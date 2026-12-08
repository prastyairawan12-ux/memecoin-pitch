"""One-line memecoin pitch: writes the entry to /output/entry.txt.

Revision pass 2: pins the expected length and sha256, rejects any
newline / carriage-return / leading-or-trailing whitespace in the
entry, and checks the output file mode is exactly 0o644 after writing.
"""

import hashlib
import os
import stat

ENTRY = "$SLEEP: the coin that pays you to do nothing \u2014 stake your dreams, rug your alarm clock, moon while you nap."
EXPECTED_LENGTH = 107
EXPECTED_SHA256 = "7342c7b33d3353400af13e253c8a8610499c9b0a5e10152c5ecaa67ae53000be"
OUTPUT = "/output/entry.txt"


def validate_entry(text: str) -> bytes:
    """Return the UTF-8 bytes of a valid entry, else raise ValueError."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must not contain a newline or carriage return")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if not (1 <= len(text) <= 160):
        raise ValueError(f"entry length {len(text)} outside gate 1-160")
    if len(text) != EXPECTED_LENGTH:
        raise ValueError(
            f"entry length {len(text)} != pinned expected {EXPECTED_LENGTH}"
        )
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    return text.encode("utf-8")


def main() -> None:
    data = validate_entry(ENTRY)
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    # Write directly to the output path (no temp file + rename).
    with open(OUTPUT, "wb") as f:
        f.write(data)
    os.chmod(OUTPUT, 0o644)
    # Post-write mode check: exactly 0o644.
    mode = stat.S_IMODE(os.stat(OUTPUT).st_mode)
    if mode != 0o644:
        raise SystemExit(f"output mode is {oct(mode)}, expected 0o644")
    # Verify after write: exact bytes and pinned sha256.
    with open(OUTPUT, "rb") as f:
        written = f.read()
    if written != data:
        raise SystemExit("entry.txt bytes differ from expected")
    digest = hashlib.sha256(written).hexdigest()
    if digest != EXPECTED_SHA256:
        raise SystemExit(f"sha256 mismatch: {digest}")
    print(f"Wrote {OUTPUT}: {len(ENTRY)} chars, mode 0o644, sha256 {digest}")


if __name__ == "__main__":
    main()
