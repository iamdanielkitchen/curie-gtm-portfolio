#!/usr/bin/env python3
"""Interactive one-key terminal runner for the Curie GTM Loom walkthrough.

Usage:
  python3 demo.py            # Press Enter to advance beat by beat
  python3 demo.py --all      # Run every beat without pausing
  python3 demo.py --step 3   # Run a single beat (1-6)
"""

import argparse
import os
import subprocess
import sys

STEPS = [
    (
        "1/6 · Guardrail check on a bad draft (should FAIL)",
        ["python3", "tools/check_draft.py", "sample_data/drafts/draft_fail.md"],
        "0:45 · Tab 3",
    ),
    (
        "2/6 · Guardrail check on the corrected draft (should PASS)",
        ["python3", "tools/check_draft.py", "sample_data/drafts/draft_pass.md"],
        "1:00 · Tab 3",
    ),
    (
        "3/6 · Schema validator + 22-row golden eval set",
        ["python3", "tools/validate.py"],
        "1:15 · Tab 3",
    ),
    (
        "4/6 · Bounce-driven email check (PR3: printed + live MX != verified)",
        ["python3", "verify_email.py", "--offline", "contact01@example.com", "contact14@example.com"],
        "1:35 · Tab 3",
    ),
    (
        "5/6 · Funnel reconciler on a snapshot with 3 planted CRM conflicts",
        ["python3", "build_metrics.py"],
        "1:55 · Tab 3",
    ),
    (
        "6/6 · Funnel reconciler after fixes (0 CRM conflicts)",
        ["python3", "build_metrics.py", "--linear", "sample_data/snapshots/linear_sample_fixed.json"],
        "2:15 · Tab 3",
    ),
]


def use_color():
    return sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def c(code, text):
    return f"\033[{code}m{text}\033[0m" if use_color() else text


def clear_screen():
    if sys.stdout.isatty():
        os.system("clear")


def run_step(title, cmd, beat, interactive):
    if interactive:
        clear_screen()
    bar = "=" * 72
    print(c("1;36", bar))
    print(c("1;36", f"  {title}   [{beat}]"))
    print(c("1;36", bar))
    print(c("1;33", f"$ {' '.join(cmd)}"), flush=True)
    print(flush=True)
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    res = subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(__file__)), env=env)
    print()
    status = c("1;32", f"exit {res.returncode}") if res.returncode == 0 else c("1;31", f"exit {res.returncode}")
    print(f"[{status}]")
    return res.returncode


def main():
    p = argparse.ArgumentParser(description="Run the Curie GTM Loom demo beats.")
    p.add_argument("--all", action="store_true", help="Run all beats without waiting for Enter")
    p.add_argument("--step", type=int, choices=range(1, len(STEPS) + 1), help="Run only step N (1-6)")
    args = p.parse_args()

    if args.step:
        title, cmd, beat = STEPS[args.step - 1]
        run_step(title, cmd, beat, interactive=False)
        return

    interactive = not args.all and sys.stdin.isatty()
    if interactive:
        clear_screen()
        print(c("1;36", "Curie GTM System — Live Loom Demo Runner"))
        print("Press Enter to run each beat in order (Ctrl-C to exit).")
        input()

    for idx, (title, cmd, beat) in enumerate(STEPS):
        run_step(title, cmd, beat, interactive=interactive)
        if interactive and idx < len(STEPS) - 1:
            next_title = STEPS[idx + 1][0]
            input(c("2", f"\nPress Enter for next beat ({next_title})... "))

    if interactive:
        print(c("1;32", "\nAll 6 beats complete. Switch back to Tab 1 (README.md) to close."))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nDemo stopped.")
