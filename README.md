# Pomodoro Timer

A terminal-based Pomodoro timer for Windows, written in Python.

## Usage

```bash
python pomodoro.py          # Start a focus session
python pomodoro.py stats    # Show session history
python pomodoro.py config   # Show current timer settings
```

## Controls

| Key | Action |
|-----|--------|
| `s` | Skip the current block |
| `q` | Quit and save session |

## Default Settings

| Setting | Value |
|---------|-------|
| Focus | 25 min |
| Short break | 5 min |
| Long break | 15 min |
| Cycles before long break | 4 |

To change settings, edit `config.json` (created on first run).

## Requirements

Python 3.7+ — no external packages required.
