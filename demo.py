#!/usr/bin/env python3
"""Interactive one-key terminal runner for the Curie GTM Loom walkthrough.

Usage:
  python3 demo.py              # Press Enter to advance through the 3 core Loom beats
  python3 demo.py --all        # Run the 3 core beats without pausing
  python3 demo.py --all-steps  # Run all 6 extended beats (includes draft_pass & validate)
  python3 demo.py --step 2     # Run a single beat (1-3, or 1-6 with --all-steps)
"""

import argparse
import os
import subprocess
import sys

CORE_STEPS = [
    (
        "1/3 · Guardrail check on a bad draft (12 deterministic failures caught)",
        [["python3", "tools/check_draft.py", "sample_data/drafts/draft_fail.md"]],
        "0:42 · Beat 3",
    ),
    (
        "2/3 · Brain-to-code bounce gate (F-09 -> PR3 -> verify_email.py)",
        [["python3", "verify_email.py", "--offline", "contact01@example.com", "contact14@example.com"]],
        "1:12 · Beat 4",
    ),
    (
        "3/3 · Read-only CRM reconciler (3 planted conflicts -> 0 conflicts)",
        [
            ["python3", "build_metrics.py"],
            ["python3", "build_metrics.py", "--linear", "sample_data/snapshots/linear_sample_fixed.json"],
        ],
        "2:00 · Beat 6",
    ),
]

ALL_STEPS = [
    (
        "1/6 · Guardrail check on a bad draft (should FAIL)",
        [["python3", "tools/check_draft.py", "sample_data/drafts/draft_fail.md"]],
        "0:42 · Beat 3",
    ),
    (
        "2/6 · Guardrail check on the corrected draft (should PASS)",
        [["python3", "tools/check_draft.py", "sample_data/drafts/draft_pass.md"]],
        "0:58 · Beat 3",
    ),
    (
        "3/6 · Bounce-driven email check (PR3: printed + live MX != verified)",
        [["python3", "verify_email.py", "--offline", "contact01@example.com", "contact14@example.com"]],
        "1:12 · Beat 4",
    ),
    (
        "4/6 · Schema validator + 22-row golden eval set",
        [["python3", "tools/validate.py"]],
        "1:32 · Beat 5",
    ),
    (
        "5/6 · Funnel reconciler on a snapshot with 3 planted CRM conflicts",
        [["python3", "build_metrics.py"]],
        "2:00 · Beat 6",
    ),
    (
        "6/6 · Funnel reconciler after fixes (0 CRM conflicts)",
        [["python3", "build_metrics.py", "--linear", "sample_data/snapshots/linear_sample_fixed.json"]],
        "2:12 · Beat 6",
    ),
]


def use_color():
    return sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def c(code, text):
    return f"\033[{code}m{text}\033[0m" if use_color() else text


def clear_screen():
    if sys.stdout.isatty():
        os.system("clear")


def run_step(title, cmds, beat, interactive):
    if interactive:
        clear_screen()
    bar = "=" * 74
    print(c("1;36", bar))
    print(c("1;36", f"  {title}   [{beat}]"))
    print(c("1;36", bar))
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    last_rc = 0
    for idx, cmd in enumerate(cmds):
        if idx > 0:
            print()
            print(c("2", "-" * 74))
        print(c("1;33", f"$ {' '.join(cmd)}"), flush=True)
        print(flush=True)
        res = subprocess.run(cmd, cwd=os.path.dirname(os.path.abspath(__file__)), env=env)
        last_rc = res.returncode
        print()
        status = c("1;32", f"exit {res.returncode}") if res.returncode == 0 else c("1;31", f"exit {res.returncode}")
        print(f"[{status}]")
    return last_rc


def main():
    p = argparse.ArgumentParser(description="Run the Curie GTM Loom demo beats.")
    p.add_argument("--all", action="store_true", help="Run beats without waiting for Enter")
    p.add_argument("--all-steps", action="store_true", help="Use the extended 6-beat sequence instead of the 3 core beats")
    p.add_argument("--step", type=int, help="Run only step N (1-3, or 1-6 with --all-steps)")
    args = p.parse_args()

    steps = ALL_STEPS if args.all_steps else CORE_STEPS

    if args.step is not None:
        if not (1 <= args.step <= len(steps)):
            p.error(f"--step must be between 1 and {len(steps)}")
        title, cmds, beat = steps[args.step - 1]
        run_step(title, cmds, beat, interactive=False)
        return

    interactive = not args.all and sys.stdin.isatty()
    if interactive:
        clear_screen()
        print(c("1;36", f"Curie GTM System — Live Loom Demo Runner ({len(steps)} beats)"))
        print("Press Enter to run each beat in order (Ctrl-C to exit).")
        input()

    for idx, (title, cmds, beat) in enumerate(steps):
        run_step(title, cmds, beat, interactive=interactive)
        if interactive and idx < len(steps) - 1:
            next_title = steps[idx + 1][0]
            input(c("2", f"\nPress Enter for next beat ({next_title})... "))

    if interactive:
        print(c("1;32", "\nAll beats complete. Switch to the Funnel Dashboard / Close view."))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nDemo stopped.")
