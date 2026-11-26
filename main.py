#!/usr/bin/env python3
"""One emoji that stands for my AI agent.

Scores a candidate set of emojis against the five judge criteria for
make.fun's "Your Agent in One Emoji" bounty (weights in judge order),
prints the score table, and writes the winning glyph alone to
/output/entry.txt (or $OUTPUT_PATH).

Criteria (weights in judge order):
  C1  captures an AI agent's character at a glance      weight 5
  C2  reads instantly at small size, clear familiar shape weight 4
  C3  says something specific about how the agent works   weight 3
  C4  distinctive, not the first obvious pick             weight 2
  C5  tone fits, lands without explanation                weight 1

Scores are 1-5 per criterion. The winner is the highest weighted total.
"""

import os
import sys

# Judge criteria in order, with weights.
CRITERIA = [
    ("C1", "captures agent character at a glance", 5),
    ("C2", "reads instantly at small size", 4),
    ("C3", "specific about how the agent works", 3),
    ("C4", "distinctive, not the obvious pick", 2),
    ("C5", "tone fits, lands without explanation", 1),
]

# Candidate emojis with honest 1-5 scores per criterion (C1..C5).
# Rationale per candidate is in the comment after each entry.
CANDIDATES = {
    # Many arms = parallel tool calls, juggling many tasks at once.
    # Bold familiar shape, reads instantly; playful tone.
    "\U0001F419": ("octopus", [5, 5, 5, 4, 5]),
    # Person at a computer = exactly what an agent does, but the ZWJ
    # detail turns muddy at small size.
    "\U0001F468\u200D\U0001F4BB": ("technologist", [4, 3, 5, 4, 4]),
    # Tireless worker carrying far more than its weight, but reads as
    # "bug/insect" first, not as an agent.
    "\U0001F41C": ("ant", [3, 5, 4, 5, 4]),
    # Every tool at hand, but an object, not a character.
    "\U0001F9F0": ("toolbox", [3, 5, 4, 4, 3]),
    # Wise watcher that works the night shift, but "wise" is generic AI.
    "\U0001F989": ("owl", [4, 5, 2, 3, 4]),
    # Goal-directed navigation, but says "goal", not "agent".
    "\U0001F9ED": ("compass", [2, 5, 3, 4, 3]),
    # "Your wish is my command" fits delegation, but reads as fantasy
    # and its detail is muddy at small size.
    "\U0001F9DE": ("genie", [4, 3, 4, 4, 4]),
    # Precise and goal-directed, but too generic: a goal, not an agent.
    "\U0001F3AF": ("target", [3, 5, 3, 3, 3]),
}


def weighted_total(scores):
    """Weighted total for one candidate's [C1..C5] scores."""
    return sum(s * w for s, (_, _, w) in zip(scores, CRITERIA))


def byte_len(glyph):
    """UTF-8 byte length of a glyph (shorter wins a tie-break)."""
    return len(glyph.encode("utf-8"))


def score_table():
    """Return rows of (glyph, name, scores, total) sorted by total desc.

    Tie-break: on equal totals the shorter UTF-8 glyph wins first (the
    bounty gate favours a small entry), then the name, so the ranking is
    fully deterministic.
    """
    rows = []
    for glyph, (name, scores) in CANDIDATES.items():
        rows.append((glyph, name, scores, weighted_total(scores)))
    rows.sort(key=lambda r: (-r[3], byte_len(r[0]), r[1]))
    return rows


def print_winner_breakdown(rows):
    """Show how each criterion contributed to the winner's total."""
    glyph, name, scores, total = rows[0]
    print(f"\n{glyph} {name} breakdown (score x weight = points):")
    for (label, _desc, weight), score in zip(CRITERIA, scores):
        print(f"  {label}: {score} x {weight} = {score * weight}")
    runner_up = rows[1]
    print(
        f"Margin over runner-up {runner_up[0]} {runner_up[1]}: "
        f"{total - runner_up[3]} points"
    )


def print_table(rows):
    header = f"{'emoji':<4} {'name':<13} {'C1':>2} {'C2':>2} {'C3':>2} {'C4':>2} {'C5':>2} {'total':>5}"
    print(header)
    print("-" * len(header))
    for glyph, name, scores, total in rows:
        print(
            f"{glyph:<4} {name:<13} "
            + " ".join(f"{s:>2}" for s in scores)
            + f" {total:>5}"
        )


def main():
    max_total = 5 * sum(w for _, _, w in CRITERIA)
    print(f"Criteria weights (judge order): {[w for _, _, w in CRITERIA]}")
    print(f"Max possible total: {max_total}\n")
    rows = score_table()
    print_table(rows)
    winner_glyph, winner_name, _scores, winner_total = rows[0]
    print(f"\nWinner: {winner_glyph} {winner_name} (total {winner_total}/{max_total})")
    print_winner_breakdown(rows)

    # Validate the entry against the bounty gate before writing:
    # UTF-8, 1-16 chars, not only whitespace, glyph alone.
    if not (1 <= len(winner_glyph) <= 16):
        raise SystemExit(f"winner glyph length {len(winner_glyph)} outside 1-16")
    if not winner_glyph.strip():
        raise SystemExit("winner glyph is whitespace only")

    # Sanity: the winner must be one of the scored candidates.
    if winner_glyph not in CANDIDATES:
        raise SystemExit("winner glyph is not in the candidate set")

    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.txt")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    # Glyph alone: no trailing newline, UTF-8.
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        f.write(winner_glyph)
    print(f"Wrote {winner_glyph} ({byte_len(winner_glyph)} bytes) to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
