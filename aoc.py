"""Advent of Code helper CLI. See COMMANDS.md."""

from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DAYS = ROOT / "days"
TEMPLATE = ROOT / "template" / "solution.py"
DEFAULT_YEAR = 2026

# Never allow these into a commit (AoC asks not to publish inputs/puzzle text).
FORBIDDEN = (".env", "input.txt", "example.txt")


def load_env() -> None:
    """Load KEY=VALUE pairs from .env into os.environ (no dependency needed)."""
    env = ROOT / ".env"
    if not env.exists():
        return
    for line in env.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def year() -> int:
    return int(os.environ.get("AOC_YEAR") or DEFAULT_YEAR)


def today_day() -> int:
    today = dt.date.today()
    if today.month != 12:
        sys.exit("not December - pass a day number")
    return today.day


def day_dir(day: int) -> Path:
    return DAYS / f"day{day:02d}"


def rel(p: Path) -> str:
    return str(p.relative_to(ROOT))


# ---------------------------------------------------------------- input / scaffold

def fetch_input(day: int, force: bool = False) -> bool:
    """Download input.txt. Returns True if a non-empty input is available."""
    target = day_dir(day) / "input.txt"
    if target.exists() and target.stat().st_size > 0 and not force:
        return True
    session = os.environ.get("AOC_SESSION", "").strip()
    if not session:
        print("AOC_SESSION missing in .env -> cannot download input")
        return False
    url = f"https://adventofcode.com/{year()}/day/{day}/input"
    req = urllib.request.Request(
        url,
        headers={
            "Cookie": f"session={session}",
            "User-Agent": os.environ.get("AOC_USER_AGENT") or "personal-aoc-runner (python urllib)",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read()
    except urllib.error.HTTPError as e:
        hint = {400: "cookie invalid/expired", 404: "puzzle not unlocked yet"}.get(e.code, "")
        print(f"input download failed: HTTP {e.code} {hint}")
        return False
    except urllib.error.URLError as e:
        print(f"input download failed: {e.reason}")
        return False
    target.write_bytes(body)
    print(f"downloaded input -> {rel(target)}")
    return True


def scaffold(day: int) -> None:
    d = day_dir(day)
    d.mkdir(parents=True, exist_ok=True)
    sol = d / "solution.py"
    if not sol.exists():
        shutil.copy(TEMPLATE, sol)
        print(f"created {rel(sol)}")
    (d / "example.txt").touch()
    fetch_input(day)
    print(f"puzzle: https://adventofcode.com/{year()}/day/{day}")


# ---------------------------------------------------------------- run

def load_solution(day: int):
    path = day_dir(day) / "solution.py"
    sys.path.insert(0, str(ROOT))  # so `from utils import *` works
    spec = importlib.util.spec_from_file_location(f"day{day:02d}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def cmd_run(day: int, example: bool, part: int | None) -> None:
    if not (day_dir(day) / "solution.py").exists():
        scaffold(day)
    if example:
        file = day_dir(day) / "example.txt"
    else:
        if not fetch_input(day):
            sys.exit(f"no input - paste it into {rel(day_dir(day) / 'input.txt')}")
        file = day_dir(day) / "input.txt"
    data = file.read_text(encoding="utf-8").rstrip("\n") if file.exists() else ""
    if not data:
        sys.exit(f"{rel(file)} is empty - paste the example from the puzzle page")
    module = load_solution(day)
    print(f"Day {day:02d} [{'example' if example else 'input'}]")
    for p in (1, 2):
        if part and part != p:
            continue
        fn = getattr(module, f"part{p}", None)
        if fn is None:
            continue
        start = time.perf_counter()
        result = fn(data)
        ms = (time.perf_counter() - start) * 1000
        print(f"  part {p}: {result}   ({ms:.1f} ms)")


# ---------------------------------------------------------------- git

def git(*args: str, check: bool = True) -> str:
    res = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if check and res.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed:\n{res.stderr.strip()}")
    return res.stdout.strip()


def cmd_done(day: int, message: str | None, push: bool) -> None:
    d = day_dir(day)
    if not (d / "solution.py").exists():
        sys.exit(f"no solution for day {day}")

    # Stage only this day's folder (gitignore drops inputs/examples) + edits to tracked files.
    git("add", "--", rel(d))
    git("add", "-u")

    staged = [s for s in git("diff", "--cached", "--name-only").splitlines() if s]
    bad = [s for s in staged if Path(s).name in FORBIDDEN]
    session = os.environ.get("AOC_SESSION", "").strip()
    if session and len(session) > 20 and session in git("diff", "--cached"):
        bad.append("<session cookie found in staged changes>")
    if bad:
        git("reset", "-q")
        sys.exit("ABORTED, refusing to commit: " + ", ".join(bad))

    if not staged:
        print("nothing new to commit")
    else:
        print("committing:\n  " + "\n  ".join(staged))
        git("commit", "-q", "-m", message or f"Day {day:02d}")
    if push:
        git("push", "-q")
        print("pushed")


# ---------------------------------------------------------------- main

def main() -> None:
    load_env()
    parser = argparse.ArgumentParser(description="Advent of Code helper")
    sub = parser.add_subparsers(dest="cmd", required=True)

    day_help = "day number (default: today)"
    p = sub.add_parser("new", help="create day folder + download input")
    p.add_argument("day", type=int, nargs="?", help=day_help)

    p = sub.add_parser("run", help="run a day (downloads input if needed)")
    p.add_argument("day", type=int, nargs="?", help=day_help)
    p.add_argument("-e", "--example", action="store_true", help="use example.txt")
    p.add_argument("-p", "--part", type=int, choices=(1, 2))

    p = sub.add_parser("fetch", help="(re)download input")
    p.add_argument("day", type=int, nargs="?", help=day_help)

    p = sub.add_parser("done", help="commit solution and push")
    p.add_argument("day", type=int, nargs="?", help=day_help)
    p.add_argument("-m", "--message", help="commit message (default: 'Day NN')")
    p.add_argument("--no-push", action="store_true")

    args = parser.parse_args()
    day = args.day or today_day()
    if not 1 <= day <= 25:
        sys.exit("day must be 1-25")

    if args.cmd == "new":
        scaffold(day)
    elif args.cmd == "run":
        cmd_run(day, args.example, args.part)
    elif args.cmd == "fetch":
        day_dir(day).mkdir(parents=True, exist_ok=True)
        fetch_input(day, force=True)
    elif args.cmd == "done":
        cmd_done(day, args.message, not args.no_push)


if __name__ == "__main__":
    main()
