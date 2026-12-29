# Decisions: five open rules (T008-sys-decide)

- version: 1
- task ID: T008-sys-decide (piece: decisions)
- author role: development-systems-designer
- status: crew decisions, made because the lead told the crew to make them. These are not the lead's words and not lead approvals.
- inputs read: brief `work/T008/briefs/T008-sys-decide.md`; the GDD parts my role file names; T008 temp notes; `work_order.md`; `work/T008/fact_finding/sys-disarm.1-research.md`; `work/T008/qa_report_qa-road-purse.md`; `work/T008/software_report_sw-fewer.md` (alignment lines); `work/T008/design/day-rules.md` §4; `work/T008/design/talk-rules_v3.md` (likes); code: `DDGameStore_World.cpp` (TryDisarmTrap), `DDWatchers.cpp` (HobbRumour, HobbStep), `DDSeer.cpp` (FillRumour, Pool); data: `rules.json` (search, suppression), `monsters.json`, `seer_lines.json` (hobb_rumour_nouns).
- evidence: STATIC (reading code and data). Nothing run. I did not open the reference bake (`/mnt/c/Users/matth/DelveDeeperTest_bake`). The research team had already looked at the trap question and found nothing on the reference games (sys-disarm.1-research.md).

## 1. A failed disarm sets the trap off

**Decision.** A failed disarm springs the trap on the hero at once, with no roll to resist it, and the hero gets the trap XP for a sprung trap. The trap is then spent, the same as any sprung trap. A night's rest resets it, as the game does now. The hero cannot try again while it is armed, because the failure has already set it off.

**Why.** The GDD says "A found trap can be disarmed or avoided. A triggered trap goes off". A failed disarm is the plainest way a trap gets triggered. It is the usual rule in comparable games: Wizardry and the RPGClassics page say so, though not the reference games (sys-disarm research). It makes the choice between disarming and avoiding a real one, since avoiding is safe and earns less XP (10 against 15). It is also already built.

**The game today.** `TryDisarmTrap` (DDGameStore_World.cpp:1304-1342) does exactly this: it says the trap's own `disarm_failed_<type>` line and springs the trap with no resist. The chance is `TrapDisarmChancePct(Dex)` minus 5 for each point of difficulty.

**To build.** Nothing.

## 2. Hobb gives one rumor a day

**Decision.** Each hero gets one new rumor from Hobb per in-game day. If they ask again that day, Hobb says the same rumor again. No new line is needed. The new rumor comes after the next day advance, through a rest attempt or a Wait.

**Why.** The GDD says Hobb "can be asked for rumors, chosen at random". It sets no limit. Without one, a friendly or allied Hobb is a free seer you can ask over and over, and the seer charges gold for one reading a day. Hobb's other daily things already run once a day: the coin and the refusal. Haggling is also once a day in the GDD. One a day keeps the rumor tied to the daily update that drives his standing.

**The game today.** There is no limit. Each ask takes the next line from his stage's pool (`GRumourTurn`, DDWatchers.cpp:1265). The cursor lives only in memory.

**To build (small, Software Engineer).** In `HobbStep(Rumour)`, keep the rumor given today for each hero, as a day and its text. If it is the same day, return the stored text. Otherwise make a new one and store it. Keeping it in memory is fine for the demo. Losing it on load gives one extra rumor, which is harmless. Optional, not required: pick by random number rather than in turn, to match "chosen at random".

## 3. Hobb can say where a dead body lies

**Decision.** Yes. A body is one of the things Hobb's useful rumors can name, at friendly and allied stage. It goes through the same seer reading: a direction from the entrance and a rough distance, which may be off by one step at friendly and is exact at allied.

**Why.** The GDD's list for Hobb ("such as where monsters or items are, or the adventurer's standing with the gods") is a set of examples, not a closed list. Death recovery is a core loop of the demo (Switch, then fetch the body), and a fond Hobb who helps find it is a strong reward for standing. It is the kind of thing the GDD means by "more accurate and more helpful the more the beggar likes the adventurer". The seer still gives more: he works at any standing, and Hobb gives bodies only when he likes you and only one rumor a day (decision 2).

**The game today.** Already in. `DDSeer::Pool` adds bodies that are lying, waiting or being fetched (DDSeer.cpp:593-600), and `hobb_rumour_nouns.body` = "someone's body" exists in seer_lines.json.

**To build.** Nothing. (A side note, not part of this question: Hobb's standing-with-the-gods rumor cannot be made through FillRumour, because standing has no place. That is the Narrative Designer's and the Software Engineer's to add later, if wanted.)

## 4. Roads to the boss for a new hero

**Decision.**
- **The long way round** (entry_hall, collapsed_gallery, c_9_2 to c_9_4, room_9_5, toll_hall, barracks) is **the road every new hero must be able to take**. It reaches the boss and the 100-gold purse that pays his toll. This is the road that guarantees the win by hand.
- **The direct road past the ore-lift wraiths stays hard on purpose.** It is not meant for a fresh level-1 hero. A hero can still get through by fleeing (one free strike from each enemy), by talking (wraiths like magic), or later, with better gear and levels. Nothing changes on this road.
- **The secret way (e09) stays an optional shortcut.** It is found by searching or with magic, as the GDD says. Searching can be repeated, so a warrior's 6% per search costs time (about 11 tries at 3 s each), not the road. Thieves (+10) and characters with good Intelligence and Wisdom find it sooner, and that is the class difference the search formula is for. No change.

**Why.** The GDD wants choices about "whom to fight or avoid and where to explore", and one guaranteed road with a dangerous road and a hidden road beside it is that choice. Making the wraiths or the search easier would remove it. QA showed the long way works for a level-1 warrior: the purse was taken, the bandits did not attack, and no potion was needed (qa-road-purse, Q1, EXECUTED).

**The game today.** The long way works for a warrior. The wraiths beat a warrior with 4 potions. e09 was not found in 30 searches, which is about a 16% chance at 6%, so it is not a bug.

**To build / to test.**
- **Must, Software Engineer:** BUG-1, the purse comes back on every load (`DDDemoDirector.cpp:441`, `bPurseTaken` never saved). Save it with the world's loot.
- **Must, QA:** walk the long way with a new **mage** and a new **thief** too, fighting back and drinking below half HP. The warrior reached the purse at 3 HP only because the script did not fight back against the crawler in room_9_5. If a new mage cannot get through with real play, the crew fixes that crawler: move it or weaken it, data only. The road stays.
- Nothing else.

## 5. Kills thin out monsters by type, not by alignment, in the demo

**Decision.** In the demo, a kill thins out spawns of **the same monster type in the same area** only. Creature alignment plays no part.

**Why.** The GDD says "matching creature types and/or alignments". The "or" means type alone meets it. The demo's monsters have no alignment in the data (`monsters.json` has none), and each of the three types is its own kind, so an alignment rule would only spread the cut to other types and blur the clear lesson: kill crawlers here, and fewer crawlers come here. Alignment matching is kept for the full game, where many types share an alignment. It would then go in as a smaller, second cut to other types of the same alignment in that area. The lines in day-rules.md §4 ("and alignment, where the group has one") already fit this: no demo group has one.

**The game today.** `sw-fewer` keys the cut by (Kind, Area) only (software_report_sw-fewer.md:51), with the numbers in `rules.json` `suppression`. That already matches this decision.

**To build.** Nothing.

## Test criteria for QA
1. A trap whose disarm fails goes off on that try: there is damage or an effect, one line, and the trap counts as sprung.
2. On the same day, asking Hobb for a rumor twice gives the same text both times. After a rest it can differ.
3. With a hero lying dead and Hobb friendly or allied, the useful rumors can name "someone's body".
4. A new warrior, thief and mage each walk the long way to the barracks purse and pay the toll, without changing any test settings. The purse stays taken after the dungeon loads again.
5. Killing crawlers in an area lowers only the crawlers' spawn odds there, after the next day advance.

STATUS: built
OUTPUTS: work/T008/design/decisions-rules.md
ISSUES: see the reply.
