#!/usr/bin/env python3
"""wake_after_limit.py: the last-ditch failsafe. It wakes the chat session after a token cutoff. It uses no tokens itself.

The user's words (2026-12-24): "if you ever hit 99% of a 5 hour budget, trigger a small program [...] to wake you up again and
resume after the 5 hour session concludes. it tries every 5 minutes after its first attempt."

The chat session starts these ahead of time as background commands. A background command that ends wakes the chat session, and
each can do that once, so every try is its own waiting process:

  wake_after_limit.py guard     looks every 30 seconds; trips at 99% of the 5-hour limit by our count, or at a real cutoff
  wake_after_limit.py try N     waits for the trip, then for the reset, then ends (try 1 a minute after it, each next 5 minutes later)
  wake_after_limit.py trip      the chat session trips it by hand when the app's meter says 99%
  wake_after_limit.py awake     the chat session is awake: clear the trip (then stop the other tries by their task ids)
  wake_after_limit.py status

Standard library only.
"""
import datetime as dt, json, os, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import token_pace  # noqa: E402  (same folder)

TRIP = token_pace.DATA / "wake_trip.json"
CHAT = Path(os.environ.get("DD_WAKE_CHAT") or
            "/mnt/c/Users/matth/.claude/projects/C--src-Rep-One/e6310c20-1082-4c41-8e72-cf628929cd98.jsonl")
MARK, LOOK, FIRST, EVERY = 0.99, 30, 60, 300
MESSAGE = """WAKE-UP, try {n}. The 5-hour token limit ran out (or came within 1%), and it has reset at {reset} Eastern.
This is your own failsafe program, which the user asked for. If you can read this, it worked. Do this now:
1. Close it: run `wake_after_limit.py awake`, then stop the other waiting tries by their task ids.
2. Read the app's usage meter and calibrate token_pace.py for the new 5 hours.
3. Pick up the job where the cutoff left it: look at which runs were cut off (live_status.py, the task outputs, the newest entry
   in status_report.md), start those again, and restart the watches, the Dev Theatre and the Status Checker if they stopped.
4. Tell the user when it was cut off, when it started again, and what was lost.
5. Start a fresh set of this failsafe for the new 5 hours."""


def cut_off(since):
    """True when the chat's newest entries hold a usage-limit error from this 5-hour window."""
    try:
        with open(CHAT, "rb") as f:
            f.seek(max(0, f.seek(0, 2) - 400_000))
            lines = f.read().splitlines()
    except OSError:
        return False
    for line in reversed(lines):
        if b'"isApiErrorMessage":true' not in line and b'"isApiErrorMessage": true' not in line:
            continue
        try:
            row = json.loads(line)
            when = dt.datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00")).timestamp()
            text = json.dumps(row.get("message", {}).get("content", "")).lower() + str(row.get("error", "")).lower()
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
        if when >= since and "limit" in text and ("hit your" in text or "reached" in text or "resets" in text):
            return True
    return False


def trip(why, f):
    reset = f["window"] + token_pace.WINDOW
    token_pace.save(TRIP, {"at": time.time(), "why": why, "reset": reset})
    print(f"TRIPPED: {why}. The tries start after {token_pace.clock(reset)} Eastern.", flush=True)


def guard():
    while not TRIP.exists():
        try:
            f = token_pace.refresh()
            if f["total"] >= f["limit"] * MARK:
                return trip(f"our count is at {100 * f['total'] / f['limit']:.0f}% of the 5-hour limit", f)
            if cut_off(f["window"]):
                return trip("the chat was cut off by the limit", f)
        except Exception as e:  # a failed look must not end the guard
            print(f"look failed: {e}", file=sys.stderr, flush=True)
        time.sleep(LOOK)


def attempt(n):
    while True:
        t = token_pace.load(TRIP, None)
        if t and time.time() >= t["reset"] + FIRST + (n - 1) * EVERY:
            print(MESSAGE.format(n=n, reset=token_pace.clock(t["reset"])), flush=True)
            return
        time.sleep(min(LOOK, 10))


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "guard":
        guard()
    elif cmd == "try":
        attempt(int(sys.argv[2]))
    elif cmd == "trip":
        trip("the app's meter says 99%", token_pace.refresh())
    elif cmd == "awake":
        TRIP.unlink(missing_ok=True)
        print("Awake. The trip is cleared.")
    else:
        t = token_pace.load(TRIP, None)
        print(f"tripped at {token_pace.clock(t['at'])}: {t['why']}; reset {token_pace.clock(t['reset'])}" if t else "not tripped")


if __name__ == "__main__":
    main()
