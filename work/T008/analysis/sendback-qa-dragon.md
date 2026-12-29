I answered the three questions. One thing first: this rejection is from 7:15 AM Eastern, and the lead has already ruled on it. It is the QA run that started the hunt for proof of exactly 35% opacity. At 7:45 the lead wrote "0.005% tolerance on 'make the fire kinda seethroughish' is a enormous waste". By 11:29 the dragon was being rebuilt as part of "the fresh dragon run" inside The Works. A second QA brief was written (`T008-qa-dragon-2.md`), but there is no `qa-dragon-2.md` review. So this question about the send-back may be a stale request coming round again, not a new failure.

**Is this about something a player would see?**
Partly. A player would notice fire that shows while the dragon idles, a dragon standing in the arch, or a pause that is clearly not about 2 seconds. A player would not notice whether the fire is 35% opaque or 40%, only whether it looks see-through. QA's own picture at 900 cm already shows "a pale, orange-tinged flame… it looks light", so that question has its answer. The "?" on the punchlines stays; the Critic approved them.

**What has it cost the lead in time, and what will the fix cost?**
It has cost about five hours (7:15 AM to now), most of the morning's dragon work, and the lead having to step in. The fix is one look, not new tests: one picture before the punchline with the head in frame, and one picture from the entrance. Both are shots from the planned "walk up, press, take a picture" test, or a frame from the recording the lead asked for.

**Solve it, work around it, or move on?**
Move on from this send-back. Don't send it to the Curator, the AI Integration Engineer or research to measure opacity; that is the routing the lead ruled against. Fold the two real checks (no fire at idle, clear of the arch) into the fresh dragon run. The test there is "does it look see-through, and does it wait about 2 seconds", which a person watching the recording can answer.

**Questions this raises:**
- Which of the lead's words does this check come from? "35% opacity" came from the lead, but the lead meant it as "kinda seethroughish". QA turned the number into a pass/fail check. This is the same misreading of intent the lead already described at 9:12 AM.
- QA asked for a fix to opacity measurement and sent it to two other roles. That is how this rejection became the morning's waste. Did anyone go through that list and ask "do we even need this?" The Producer's 10:51 AM plan says that question will now have an owner.
- Why did a stale send-back reach me as new? If the desk or the launcher re-fires old rejections, every old reject could start the loop again.

STATUS: done
OUTPUTS: none
ISSUES:
- Producer: retire the 7:15 AM qa-dragon rejection, and either close `T008-qa-dragon-2.md` or fold it into the fresh dragon run, so it isn't sent again. The two checks that matter (no fire at idle, clear of the arch) go into that run's one ready-made test or its recording.
- Producer: find out why an old send-back reached me as new. If something re-fires old rejections automatically, that is a process fault.
