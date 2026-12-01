# Commands

Run from the repo folder:

```powershell
cd $HOME\Desktop\advent-of-code
```

Day number is optional everywhere; it defaults to today's date.

| Command | What it does |
|---|---|
| `python aoc.py run` | Run today's solution on real input (creates folder + downloads input first if missing) |
| `python aoc.py run -e` | Run on `example.txt` (paste the sample from the puzzle page there) |
| `python aoc.py run -p 2` | Run only part 2 |
| `python aoc.py run 5` | Run a specific day |
| `python aoc.py new` | Just create today's folder + download input |
| `python aoc.py fetch` | Force re-download input |
| `python aoc.py done` | Commit today's solution as `Day NN` and push |
| `python aoc.py done -m "msg"` | Commit with custom message and push |
| `python aoc.py done --no-push` | Commit only |

## Typical day

```powershell
python aoc.py new          # folder + input
# paste sample into days\dayNN\example.txt, write part1 in solution.py
python aoc.py run -e       # check against sample
python aoc.py run          # real answer
python aoc.py done         # commit + push
```

## What gets committed

`done` stages only `days/dayNN/` and edits to already-tracked files (e.g. `utils.py`).
`.gitignore` keeps out `.env`, `input.txt`, `example.txt`. `done` also aborts if any of
those, or your session cookie, ends up staged.

## Cookie

Put it in `.env` as `AOC_SESSION=...`. Lasts about a month; if downloads fail with
HTTP 400, grab a fresh one.
