#!/usr/bin/env python3
"""analyst_wait.py: how the Systems Analyst stays on watch. It blocks until there is something to look at.

Usage: python3 -I orchestration/analyst_wait.py <task> [--wait S] [--peek]
Prints one of: NEW (look, then call again), NOTHING NEW (call again), LEAVE (finish the report and end).
"""
import argparse, json, pathlib, sys, time

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import crew_records  # noqa: E402
import dev_theatre as dt  # noqa: E402
import producer_talk_live  # noqa: E402

IDLE_LEAVE = 15 * 60


def counts(task):
    """Work rows and failures, leaving out the analyst's own helpers so it does not wake itself."""
    work, _ = dt.ledger(task)
    fails, _ = dt.failures(task)
    return (len([r for r in work if not dt.is_helper(r)]), len([f for f in fails if not dt.is_helper(f)]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("task")
    ap.add_argument("--wait", type=int, default=540)
    ap.add_argument("--peek", action="store_true", help="do not record what was seen")
    a = ap.parse_args()
    seen_file = ROOT / "work" / a.task / "analysis" / "analyst_seen.json"
    seen = json.loads(seen_file.read_text(encoding="utf-8")) if seen_file.is_file() else {}
    seen = {"work": 0, "fails": 0, "stalls": [], "started": time.time(), **seen}
    report = ROOT / "work" / a.task / "packets" / "report.md"
    end = time.time() + a.wait
    while True:
        now = time.time()
        work, fails = counts(a.task)
        said, talked = producer_talk_live.sync(a.task)      # the Producer is crew, and so is what the lead tells it
        stalls = [] if dt.build_log_writing(10, now) else [
            r for r in dt.live_status.runs(a.task, 10, now)
            if r["state"] == "quiet" and "-analyst-" not in r["label"] and r["name"] not in seen["stalls"]
            and r["age"] < 3600]
        written = producer_talk_live.orders(a.task)
        fresh = [o for o in written if o not in seen.get("orders", [])]
        if work > seen["work"] or fails > seen["fails"] or stalls or said > seen.get("said", 0) or fresh:
            names = ", ".join(r["label"] for r in stalls) or "none"
            if fresh:
                print("NEW ORDERS, just written: " + ", ".join(f"work/{a.task}/briefs/{o}.md" for o in fresh) + ". In each, read the part the Producer "
                      "added before anything else. Is there something in it to prove that the lead never asked for?")
            told = [j for j in crew_records.jobs(a.task) if j["review"] and j["label"] not in seen.get("verdicts", [])]
            if told:
                print("VERDICTS: " + "; ".join(f"{j['short']} on {j['piece']}: {crew_records.how(j)}" for j in told)
                      + ". Would a player notice what they talk about?")
            print(f"NEW: {work - seen['work']} newly finished work runs, {fails - seen['fails']} new failures, newly quiet "
                  f"runs: {names}, {said - seen.get('said', 0)} new things said between the lead and the Producer. The Producer is crew: "
                  f"read the end of work/{a.task}/producer_live.md, what they say and what the Producer did. "
                  "Look, ask what needs asking, then run this command again.")
            if not a.peek:
                seen.update(work=work, fails=fails, said=said, orders=written, verdicts=seen.get("verdicts", []) + [j["label"] for j in told], stalls=seen["stalls"] + [r["name"] for r in stalls])
                dt.write_file(seen_file, json.dumps(seen) + "\n")
            return
        if report.is_file() and report.stat().st_mtime >= seen["started"]:
            print("LEAVE: the Producer has written the final report. Write down any question you still have and end now.")
            return
        streams = [p for p in (ROOT / "work" / a.task / "live").glob("*.jsonl") if "-analyst-" not in p.name]
        newest = max((p.stat().st_mtime for p in streams + dt.build_logs()), default=0)
        newest = max(newest, talked)
        if now - newest > IDLE_LEAVE:
            print("LEAVE: no crew activity for 15 minutes. Write down any question you still have and end now.")
            return
        if now >= end:
            print("NOTHING NEW yet. Run this command again.")
            return
        time.sleep(min(15, max(1, end - now)))


if __name__ == "__main__":
    main()
