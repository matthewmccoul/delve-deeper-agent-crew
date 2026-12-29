v1 | T008-qa-spell-talk | development-qa-tester | done | read: brief, decisions-first-spell.md, decisions-talk-xp.md | EXECUTED: work/unreal_logs/test_t008_qa_spell_talk_test_20261227T162809Z.log (exit 0)
Script: Tests/t008_qa_spell_talk_test.py (new, mine). Results: work/unreal_logs/shots/test_t008_qa_spell_talk_test_20261227T162809Z/t008_qa_spell_talk_test_results.txt, 14 of 14 rows PASS.
Editor log opened 12/27/26 11:28:12 Eastern, which is after 11:20, so the new numbers were loaded. Both heroes made with 27 points, main stat 12, the rest at the race's lowest.
A Warrior Brann (Human, WIS 6): starts with mana 4 (expected 4). Hurt from HP 12 to 9, key 1 = Mend: HP 9 -> 12 (+3, held at the 12 max), mana 4 -> 0 (-4). PASS.
B Thief Wren (Elf, WIS 5): starts with mana 3 (expected 3). At locked door e45 (floor 1), key 1 = Unlock: mana 3 -> 0 (-3), unlocked False -> True; log "DDEVENT door character=c2 door=e45 method=magic result=opened". PASS. The failed-cast case was not run.
C1 Brann gives con_potion to mon_1 (cave crawler, liked): score 10 -> 25, stage hostile -> threatening, class XP 0 -> 120 (+120); log "xp 120". PASS.
C2 Score set back to 10 (DebugSetTalkScore), rest at the inn (day 1 -> 2), same gift: score 10 -> 25, same stage again, XP 120 -> 120 (+0); log "xp 0". PASS.
Pictures, which I looked at: Saved/Screenshots/T008/t008_qa_spell_talk_test_001_A_mend_cast.png and _002_B_unlock_cast.png. Each shows the hero's sheet (HP 9/12 Mana 4/4; HP 7/7 Mana 3/3), the spell on hotbar slot 1 and the door. Each was taken at the key press, so the bars still show the numbers from before the cast.
Editor log: 1 warning, an NVIDIA TSR 16-bit VALU driver notice, not from the game. No errors. No popups in the timed shot.
Minor, test side only: apply_active returned None (the hero was placed anyway; go_down and both casts worked).
Both changes of numbers work in the game as decided. No defects.
REVIEW: approve
