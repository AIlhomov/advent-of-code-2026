# Advent of Code (Python)

My [Advent of Code 2026](https://adventofcode.com/2026) solutions. Stdlib only, no installs needed.

Puzzle inputs are not included, as the AoC author requests.

## Setup (once)

Copy `.env.example` to `.env` and paste your `session` cookie from adventofcode.com. Inputs then download automatically.

## Usage

See [COMMANDS.md](COMMANDS.md).

```powershell
python aoc.py run -e   # today's solution on example.txt
python aoc.py run      # today's solution on real input (auto-downloaded)
python aoc.py done     # commit + push
```

Each `solution.py` defines `part1(data)` and `part2(data)`; `data` is the input file as a string. Return the answer.

`utils.py` has small helpers (`ints`, `lines`, `blocks`, `grid`, `DIRS4`/`DIRS8`) and common imports.

## Layout

```
aoc.py              runner / scaffolder
utils.py            shared helpers
template/           copied for each new day
days/dayNN/         solution.py, example.txt, input.txt (gitignored)
```
