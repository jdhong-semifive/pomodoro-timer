"""
Pomodoro Timer — Terminal CLI
Usage:
  python pomodoro.py          # Start a session
  python pomodoro.py stats    # Show session history
  python pomodoro.py config   # Show/change timer settings
"""

import sys
import time
import json
import os
import datetime
import msvcrt

DATA_FILE = os.path.join(os.path.dirname(__file__), "sessions.json")
CONFIG_FILE = os.path.join(os.path.dirname(__file__), "config.json")

DEFAULT_CONFIG = {
    "focus_min": 25,
    "short_break_min": 5,
    "long_break_min": 15,
    "cycles_before_long": 4,
}

# ANSI colors
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
DIM    = "\033[2m"
RESET  = "\033[0m"

BAR_LEN = 40


def enable_ansi():
    """Enable ANSI escape codes on Windows."""
    if sys.platform == "win32":
        import ctypes
        kernel32 = ctypes.windll.kernel32
        kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)


def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return {**DEFAULT_CONFIG, **json.load(f)}
    return DEFAULT_CONFIG.copy()


def save_config(cfg):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def load_sessions():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []


def save_session(session):
    sessions = load_sessions()
    sessions.append(session)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(sessions, f, indent=2, ensure_ascii=False)


def beep():
    print("\a", end="", flush=True)


def format_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"


def progress_bar(elapsed, total, color):
    ratio = elapsed / total
    filled = int(BAR_LEN * ratio)
    bar = "█" * filled + "░" * (BAR_LEN - filled)
    pct = int(ratio * 100)
    return f"{color}[{bar}] {pct:3d}%{RESET}"


def clear_line():
    print("\r" + " " * 80 + "\r", end="", flush=True)


def kbhit():
    return msvcrt.kbhit()


def getch():
    return msvcrt.getch()


def countdown(label, total_sec, color):
    """
    Returns: 'done' | 'skip' | 'quit'
    """
    print(f"\n  {BOLD}{color}{label}{RESET}")
    print(f"  Press {BOLD}[s]{RESET} to skip  |  {BOLD}[q]{RESET} to quit\n")

    start = time.time()
    while True:
        elapsed = time.time() - start
        remaining = total_sec - elapsed
        if remaining <= 0:
            clear_line()
            return "done"

        bar = progress_bar(elapsed, total_sec, color)
        remaining_str = format_time(remaining)
        print(f"\r  {bar}  {BOLD}{remaining_str}{RESET} remaining  ", end="", flush=True)

        if kbhit():
            ch = getch().decode(errors="ignore").lower()
            if ch == "q":
                clear_line()
                return "quit"
            if ch == "s":
                clear_line()
                return "skip"

        time.sleep(0.25)


def run_session():
    enable_ansi()
    cfg = load_config()

    focus_sec  = cfg["focus_min"] * 60
    short_sec  = cfg["short_break_min"] * 60
    long_sec   = cfg["long_break_min"] * 60
    cycle_cap  = cfg["cycles_before_long"]

    print(f"\n  {BOLD}{CYAN}🍅 Pomodoro Timer{RESET}")
    print(f"  {DIM}Focus {cfg['focus_min']}m · Short break {cfg['short_break_min']}m · "
          f"Long break {cfg['long_break_min']}m (every {cycle_cap} cycles){RESET}\n")

    session_start = datetime.datetime.now()
    completed_cycles = 0
    total_focus_sec = 0

    while True:
        cycle_num = completed_cycles + 1
        label = f"Cycle {cycle_num}  —  Focus ({cfg['focus_min']} min)"
        t0 = time.time()
        result = countdown(label, focus_sec, GREEN)

        if result == "quit":
            break

        elapsed_focus = time.time() - t0 if result == "done" else 0
        total_focus_sec += elapsed_focus

        if result == "done":
            completed_cycles += 1
            beep()
            print(f"\n  {GREEN}{BOLD}✓ Focus block done! Cycle {completed_cycles} complete.{RESET}")

            if completed_cycles % cycle_cap == 0:
                break_label = f"Long Break ({cfg['long_break_min']} min) — you earned it!"
                br = countdown(break_label, long_sec, YELLOW)
            else:
                break_label = f"Short Break ({cfg['short_break_min']} min)"
                br = countdown(break_label, short_sec, CYAN)

            beep()
            if br == "quit":
                break

        elif result == "skip":
            print(f"  {YELLOW}Skipped focus block.{RESET}")
            completed_cycles += 1

    # Summary
    duration = (datetime.datetime.now() - session_start).seconds
    print(f"\n  {BOLD}{'─'*50}{RESET}")
    print(f"  {BOLD}Session Summary{RESET}")
    print(f"  Completed cycles : {CYAN}{completed_cycles}{RESET}")
    print(f"  Focus time       : {GREEN}{format_time(total_focus_sec)}{RESET}")
    print(f"  Session length   : {format_time(duration)}")
    print(f"  {BOLD}{'─'*50}{RESET}\n")

    if completed_cycles > 0:
        record = {
            "date": session_start.strftime("%Y-%m-%d"),
            "start": session_start.strftime("%H:%M"),
            "cycles": completed_cycles,
            "focus_min": round(total_focus_sec / 60, 1),
        }
        save_session(record)
        print(f"  {DIM}Session saved.{RESET}\n")


def show_stats():
    enable_ansi()
    sessions = load_sessions()
    if not sessions:
        print("\n  No sessions recorded yet. Run: python pomodoro.py\n")
        return

    print(f"\n  {BOLD}{CYAN}Session History{RESET}\n")
    print(f"  {'Date':<12} {'Start':<7} {'Cycles':>7} {'Focus':>10}")
    print(f"  {'─'*40}")

    total_cycles = 0
    total_focus  = 0.0
    for s in sessions[-20:]:  # show last 20
        print(f"  {s['date']:<12} {s['start']:<7} {s['cycles']:>7} {s['focus_min']:>9.1f}m")
        total_cycles += s["cycles"]
        total_focus  += s["focus_min"]

    print(f"  {'─'*40}")
    print(f"  {BOLD}Total  {' '*17} {total_cycles:>7} {total_focus:>9.1f}m{RESET}")
    print(f"\n  All-time: {len(sessions)} sessions recorded.\n")


def show_config():
    enable_ansi()
    cfg = load_config()
    print(f"\n  {BOLD}{CYAN}Current Config{RESET} ({CONFIG_FILE})\n")
    for k, v in cfg.items():
        print(f"  {k:<25} = {YELLOW}{v}{RESET}")
    print(f"\n  Edit {CONFIG_FILE} to change values.\n")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "start"
    if cmd == "stats":
        show_stats()
    elif cmd == "config":
        show_config()
    else:
        run_session()
