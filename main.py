#!/usr/bin/env python3
"""Defend Your Weirdest Food Combo in One Line — writes the entry to /output/entry.txt.

The entry defends watermelon + feta + hot sauce on flavor logic: cold sweet
crunch, salty cream, and a slow burn — temperature, texture, and contrast in
one tight sentence. The program writes that exact line (no trailing newline)
to /output/entry.txt and refuses to write anything that fails the gate.
"""
import hashlib
import os
import sys

ENTRY = "Watermelon, feta, and hot sauce: cold sweet crunch meets salty cream and a slow burn, so summer tastes like it planned this all along."

# Gate (RULES.txt / competition.yaml): /output/entry.txt must be UTF-8 text
# of 1-199 characters, not only whitespace.
MIN_CHARS = 1
MAX_CHARS = 199
OUTPUT_PATH = "/output/entry.txt"

# Foods the line must name: the defense is only real if the pairing is on
# the page, not just implied.
REQUIRED_FOODS = ("watermelon", "feta", "hot sauce")


class GateError(ValueError):
    """Raised when the entry fails any gate check."""


def _check_type(text):
    if not isinstance(text, str):
        raise GateError("entry is not a str")
    return text


def _check_length(text):
    n = len(text)
    if n < MIN_CHARS:
        raise GateError("entry is empty (min %d char)" % MIN_CHARS)
    if n > MAX_CHARS:
        raise GateError("entry is %d chars, over the %d cap" % (n, MAX_CHARS))
    return text


def _check_not_blank(text):
    if not text.strip():
        raise GateError("entry is only whitespace")
    return text


def _check_single_line(text):
    if "\n" in text or "\r" in text:
        raise GateError("entry must be a single line")
    return text


def _check_utf8(text):
    text.encode("utf-8")  # raises UnicodeEncodeError on surrogates
    return text


def _check_foods_named(text):
    lowered = text.lower()
    missing = [food for food in REQUIRED_FOODS if food not in lowered]
    if missing:
        raise GateError("entry does not name: %s" % ", ".join(missing))
    return text


def _check_defends_pairing(text):
    # A defense argues the case: it must carry at least one reason word
    # (flavor logic, texture, temperature, contrast) rather than a bare list.
    reason_words = ("sweet", "salty", "crunch", "cream", "burn", "cold")
    if not any(word in text.lower() for word in reason_words):
        raise GateError("entry gives no concrete reason the pairing works")
    return text


def _check_no_repeated_word(text):
    # One line, one pass: no word may repeat back-to-back (a stutter would
    # break the defense's rhythm and read as a copy-paste slip).
    words = text.lower().split()
    for prev, cur in zip(words, words[1:]):
        if prev.strip(",.:;") == cur.strip(",.:;"):
            raise GateError("entry repeats a word consecutively: %s" % cur)
    return text


# The full gate, in order: type, length, blank, single-line, UTF-8,
# foods named, defense present, no repeated word. Every check is
# independent and named.
CHECKS = (
    _check_type,
    _check_length,
    _check_not_blank,
    _check_single_line,
    _check_utf8,
    _check_foods_named,
    _check_defends_pairing,
    _check_no_repeated_word,
)


def validate(text):
    """Return True when text passes every gate check, else False."""
    try:
        for check in CHECKS:
            check(text)
    except (GateError, UnicodeEncodeError):
        return False
    return True


def entry_digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def write_entry(text, path=OUTPUT_PATH):
    # Guard: never write a line that fails the gate, even if a caller
    # passes something other than ENTRY.
    if not validate(text):
        raise GateError("refusing to write entry that fails validation")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return path


def main(argv=None):
    if not validate(ENTRY):
        print("entry failed validation", file=sys.stderr)
        return 1
    path = write_entry(ENTRY)
    written = open(path, "rb").read()
    if hashlib.sha256(written).hexdigest() != entry_digest(ENTRY):
        print("written bytes do not match entry", file=sys.stderr)
        return 1
    print("wrote %d bytes to %s (sha256 %s)"
          % (len(written), path, entry_digest(ENTRY)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
