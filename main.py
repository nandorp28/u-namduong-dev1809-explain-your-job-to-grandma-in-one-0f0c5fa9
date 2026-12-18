"""Explain a modern job to grandma in one sentence of at most 25 words.

The program holds three drafted lines, scores each one against the
checks that matter for this entry (one sentence, word budget, a precise
number, grandma reacting, and a sting in the final clause), then writes
the best-scoring line to /output/entry.txt.  When /output is not
writable (a local checkout), it falls back to ./output/entry.txt next
to this file, so the same bytes come out wherever it is run from.
"""

import os
import re
import sys

# Each draft names a modern job in plain words, gives grandma an
# everyday image to hold on to, and ends on her reaction.  The two
# ratings beside each line are my screen test, in the brief's order:
# how hard grandma laughs on one read, then how fast the everyday
# image makes the job click.  Format checks alone must not outvote
# the laugh, so the ratings carry real weight in score() below.
DRAFTS = [
    # Live selling: a real crowd, midnight hours, and grandma's bus
    # fare says she still thinks none of it counts as a job.
    ("Grandma, I sell lipstick live to 3,000 strangers at midnight, "
     "and you still slip me bus fare because I look unemployed.", 9, 8),
    # Smart doorbells: clear picture, softer laugh, no pay at stake.
    ("Grandma, I install doorbells that film visitors, and yours "
     "just sent me 14 clips of you waving at it.", 7, 8),
    # App-booked dog walking: warm and plain, the most familiar angle.
    ("Grandma, I get paid to walk six strangers' dogs booked by "
     "phone, and you still will not trust me with your cat.", 8, 7),
]

WORD_LIMIT = 25
CHAR_LIMIT = 200
JARGON = ("synergy", "leverage", "disrupt", "ecosystem", "pipeline")


def word_count(line):
    return len(line.split())


def sentence_count(line):
    # Count sentence-ending punctuation; abbreviations are not used.
    return len(re.findall(r"[.!?]+(?=\s|$)", line))


def has_number(line):
    return bool(re.search(r"\d", line)) or bool(
        re.search(r"\b(one|two|three|four|five|six|seven|eight|nine|ten)\b", line)
    )


def grandma_reacts(line):
    # Grandma must do something in the line, not just be addressed.
    tail = line.split(",", 1)[-1]
    return bool(re.search(r"\byou\b", tail)) and bool(
        re.search(r"\b(still|just|asked|slip|sent|will not)\b", tail)
    )


def sting_is_last(line):
    # The final clause, after the last comma, carries the joke's turn.
    final_clause = line.rstrip(".").rsplit(",", 1)[-1]
    return len(final_clause.split()) >= 4


def score(draft):
    line, laugh, clicks = draft
    # The laugh decides first, relatability second, format after.
    points = laugh * 10 + clicks * 5
    if sentence_count(line) == 1:
        points += 3
    if word_count(line) <= WORD_LIMIT:
        points += 3
    if len(line) <= CHAR_LIMIT:
        points += 1
    if has_number(line):
        points += 2
    if grandma_reacts(line):
        points += 2
    if sting_is_last(line):
        points += 2
    if not any(word in line.lower() for word in JARGON):
        points += 1
    # Prefer the tighter line when everything else ties.
    return points * 100 - word_count(line)


def pick_best(drafts):
    ranked = sorted(drafts, key=score, reverse=True)
    best = ranked[0][0]
    if sentence_count(best) != 1:
        raise ValueError("winning draft is not one sentence")
    if word_count(best) > WORD_LIMIT:
        raise ValueError("winning draft is over the word limit")
    return best


def output_path():
    if os.path.isdir("/output") and os.access("/output", os.W_OK):
        return "/output/entry.txt"
    here = os.path.dirname(os.path.abspath(__file__))
    folder = os.path.join(here, "output")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "entry.txt")


def main():
    line = pick_best(DRAFTS)
    path = output_path()
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    print(line)
    print(f"words={word_count(line)} chars={len(line)} -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
