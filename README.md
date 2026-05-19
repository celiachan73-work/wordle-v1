# Wordle Auto-Guesser

Automatically solves a random Wordle puzzle via the [Votee Wordle API](https://wordle.votee.dev:8000).

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
python solver.py
```

The solver loads 5-letter words from the `english-words` library, guesses against `GET /random`, filters candidates from feedback, and stops on a win or after 6 guesses.

Each run picks a random `seed` so every guess in that session targets the same hidden word (the API picks a new word on every request without `seed`).

## Configuration

Edit constants at the top of `solver.py`:

- `SIZE` — word length (default `5`)
- `MAX_GUESSES` — attempt limit (default `6`)
- `STARTER` — first guess when `SIZE` is 5 (default `raise`)
