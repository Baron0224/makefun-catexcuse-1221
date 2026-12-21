#!/usr/bin/env python3
"""Cat excuse: the gravity audit.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 280 characters,
      not only white space.
    * The entry is one funny line in English, in the
      cat's own voice: its excuse for knocking it over.

How the judge ranks lines, most important first:
    1. One funny English line, the cat's excuse, in the
       cat's voice; anything else loses.
    2. Funny on first read, sharp twist.
    3. Sounds like an unrepentant cat: gravity did it,
       it was in my way, testing physics.
    4. Concrete detail and wit over vague excuses.
    5. Quotable and original, not a stock phrase.

Candidate adjudication against the five criteria:
    * Liberation draft: "I did not knock it over. I
      liberated it from the table's tyranny. You are
      welcome." Grand, but abstract (criterion 4).
    * Wobble draft: "It wobbled. I wobbled it more.
      Science requires follow-through." Strong physics
      frame; the middle beat repeats instead of turning.
    * Audit draft, the winner: the object is indicted
      first ("too close to the edge, looking smug"), the
      cat acts with bureaucratic calm ("ran a gravity
      audit"), and the verdict is two words: "It failed."
      Concrete, unrepentant, quotable (criteria 2-5).

The validate() helper re-checks the gate and the design
locks before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 280

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

ENTRY = 'It sat too close to the edge, looking smug, so I ran a gravity audit. It failed.'


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: cat's first-person voice.
    assert "I ran a gravity audit" in text
    # Criterion 3/4: indictment before audit before verdict.
    assert text.index("looking smug") < text.index("gravity audit")
    # Criterion 2/5: two-word verdict closes the line.
    assert text.endswith("It failed.")
    # Revision lock (in-window): the whole defence stays quotable
    # at a glance — twenty words or fewer (criterion 5).
    assert len(text.split()) <= 20, len(text.split())
    # Second revision: exactly two sentences — the charge, then
    # the verdict; a third would plead (criterion 3).
    assert text.count(".") == 2
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
