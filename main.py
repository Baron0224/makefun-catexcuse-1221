#!/usr/bin/env python3
"""Cat excuse, v2: the sunbeam relocation.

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

Round feedback driving this revision:
    * v1, the gravity audit ("It sat too close to the
      edge, looking smug, so I ran a gravity audit. It
      failed."), scored 654472, rank 210/4819 in round 1 —
      strong, top ~4%. A v2 replaces it for round 2 and
      the final, so v2 must win on mechanism, not polish.
      The audit is a bureaucracy joke: clever, but the cat
      is performing an office job, and its humour needs a
      half-second of decoding. The mechanism change: the
      most cat-specific motive there is — a sunbeam. Every
      reader has seen a cat defend one. The excuse is
      "it was in my way" (criterion 3's own example) made
      concrete: the way was a sunbeam, the cat relocated
      the object with a euphemism, and the floor is blamed
      for the rest. Instant picture, no decoding.

Candidate adjudication against those five criteria:
    * Paperwork draft: "Gravity was already winning. I
      just signed the paperwork." Quotable, but it is the
      audit's bureaucracy frame again in fewer words —
      same mechanism as v1, and thinner (criterion 5).
    * Interior-design draft: "The table looked crowded.
      I edited. The floor is part of the design now."
      The cat as decorator is fresh, but nothing in it
      is cat-specific; a toddler could say it (criterion
      3), and "edited" needs the same decode as "audit".
    * Sunbeam draft, the winner: "It was sitting in my
      sunbeam. I relocated it to the floor — the sunbeam
      is mine again, and the floor did the rest." The
      offence is named in five words and it is pure cat:
      the sunbeam is property (criteria 1 and 3). "I
      relocated it" is the unrepentant euphemism — the
      cat admits the push and frames it as logistics
      (criterion 2). The closer splits the blame the way
      cats do: the sunbeam restored to its owner, the
      damage outsourced to the floor (criteria 2 and 4).
      25 words, two sentences, quotable at a glance
      (criterion 5).

Why the winner's exact wording is locked:
    * "sitting in my sunbeam" — the object is the
      trespasser; "blocking" would plead, "sitting"
      accuses.
    * "relocated" is the joke's engine: one bureaucratic
      verb, but physical and instant, unlike "audit".
    * "the sunbeam is mine again" restates ownership
      before the blame, so the last clause can be pure
      deflection: "the floor did the rest".
    * The em dash holds the two halves of the defence
      apart; a second full stop would make three
      sentences and plead (criterion 3).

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

# --- Content constants ---
OFFENCE = "sitting in my sunbeam"
EUPHEMISM = "I relocated it to the floor"
OWNERSHIP = "the sunbeam is mine again"
DEFLECTION = "the floor did the rest"

ENTRY = (
    "It was sitting in my sunbeam. I relocated it to the floor "
    "— the sunbeam is mine again, and the floor did the rest."
)


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 1: the cat's first-person voice, offence first.
    assert text.startswith("It was " + OFFENCE)
    # Criterion 3/4: offence, then euphemism, then ownership,
    # then deflection — the defence in that order.
    assert EUPHEMISM in text and OWNERSHIP in text and DEFLECTION in text
    assert text.index(OFFENCE) < text.index(EUPHEMISM)
    assert text.index(EUPHEMISM) < text.index(OWNERSHIP)
    assert text.index(OWNERSHIP) < text.index(DEFLECTION)
    # Criterion 2/5: the deflection closes the line.
    assert text.endswith(DEFLECTION + ".")
    # The sunbeam is named twice: trespassed, then restored.
    assert text.count("sunbeam") == 2
    # No v1 mechanism survives: no audit, no verdict, no
    # paperwork — this round wins or loses on the sunbeam.
    lowered = text.lower()
    for stock in ("audit", "gravity", "failed", "paperwork", "smug", "sorry"):
        assert stock not in lowered, stock
    # Revision locks: exactly two sentences — the charge,
    # then the defence; a third would plead (criterion 3).
    # Quotable at a glance: twenty-six words or fewer.
    assert text.count(".") == 2
    assert len(text.split()) <= 26, len(text.split())
    assert "!" not in text and "?" not in text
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
