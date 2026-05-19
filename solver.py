"""Wordle auto-guesser against https://wordle.votee.dev:8000/random"""

from __future__ import annotations

import random
import sys

import requests
from english_words import get_english_words_set

BASE_URL = "https://wordle.votee.dev:8000/random"
SIZE = 5
MAX_GUESSES = 6
STARTER = "raise"
TIMEOUT = 15

RESULT_EMOJI = {
    "correct": "🟩",
    "present": "🟨",
    "absent": "⬛",
}


def load_words(size: int) -> list[str]:
    words = get_english_words_set(["web2"], lower=True)
    return sorted(w for w in words if len(w) == size and w.isalpha())


def score_guess(answer: str, guess: str) -> list[str]:
    """Wordle scoring of guess against answer (duplicate-safe)."""
    n = len(answer)
    result = ["absent"] * n
    remaining = list(answer)

    for i in range(n):
        if guess[i] == answer[i]:
            result[i] = "correct"
            remaining[i] = None

    for i in range(n):
        if result[i] == "correct":
            continue
        letter = guess[i]
        if letter in remaining:
            result[i] = "present"
            remaining[remaining.index(letter)] = None

    return result


def matches(candidate: str, guess: str, feedback: list[dict]) -> bool:
    """True if candidate could be the secret given guess + API feedback."""
    expected = score_guess(candidate, guess)
    by_slot = sorted(feedback, key=lambda row: row["slot"])
    return all(expected[row["slot"]] == row["result"] for row in by_slot)


def pick_guess(candidates: list[str], attempt: int, size: int) -> str:
    if attempt == 0 and size == 5 and STARTER in candidates:
        return STARTER
    return max(candidates, key=lambda w: len(set(w)))


def format_feedback(feedback: list[dict]) -> str:
    by_slot = sorted(feedback, key=lambda row: row["slot"])
    return "".join(RESULT_EMOJI[row["result"]] for row in by_slot)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    candidates = load_words(SIZE)
    if not candidates:
        print(f"No {SIZE}-letter words loaded.", file=sys.stderr)
        sys.exit(1)

    seed = random.randint(0, 2**31 - 1)
    print(f"Puzzle seed: {seed}")

    guess_word = ""
    feedback: list[dict] = []

    for attempt in range(MAX_GUESSES):
        while True:
            if not candidates:
                print("No candidates left.")
                sys.exit(1)

            guess_word = pick_guess(candidates, attempt, SIZE)
            response = requests.get(
                BASE_URL,
                params={"guess": guess_word, "size": SIZE, "seed": seed},
                timeout=TIMEOUT,
            )

            if response.status_code == 422:
                detail = response.json().get("detail", [])
                messages = [item.get("msg", str(item)) for item in detail]
                print("Error:", "; ".join(messages), file=sys.stderr)
                sys.exit(1)

            if response.status_code == 400:
                print(f"Rejected ({guess_word}): {response.text.strip()}")
                candidates = [w for w in candidates if w != guess_word]
                continue

            response.raise_for_status()
            feedback = response.json()
            break

        print(f"{guess_word}  {format_feedback(feedback)}")

        if all(row["result"] == "correct" for row in feedback):
            print(f"Solved in {attempt + 1} guess(es): {guess_word}")
            return

        candidates = [w for w in candidates if matches(w, guess_word, feedback)]

    print(f"Failed after {MAX_GUESSES} guesses. Remaining: {len(candidates)}")
    sys.exit(1)


if __name__ == "__main__":
    main()
