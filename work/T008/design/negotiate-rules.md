# Negotiate rules (v1)

- **Version:** 1 | **Task:** T008, piece `negotiate` (done-list item 6) | **Author:** development-systems-designer
- **Status:** PROPOSAL, team decision (temp note lead-team-decides); not the lead's words. Built on talk-rules.md v4, which stays in force except where this file changes it.
- **Inputs read:** brief T008-des-negotiate.md; GDD (Negotiate, Negotiated loot, Negotiation XP, The faction, Score bands, Gods); `DDTalk.cpp`/`DDTalk.h`; `talk_rules.json` v4; `monsters.json`; `items.json`; `work/T008/design/talk-rules.md`, `monster_lines.json`.
- **Evidence:** STATIC (code reading) + SIMULATED (python3, 10,000 tries, seed 1). NOT RUN in Unreal.

## 1. What stays as the code has it (it already meets the GDD)
`Chance = clamp(35 + 5·(CHAmod + god bonus) + 3·WISmod + 2·INTmod + 2·(level−1) + StageTerm[stage] − 15 if loot + GiftTerm if gift today + Inclination (new), 5, 85)`. Roll d100, success if roll ≤ Chance. Mod = floor((stat−10)/2).
- **Level, CHA, WIS, INT:** the terms above. **Gifts:** GiftTerm today (liked +10, other +5, disliked −5), one gift a day, gift bar by stage. **Tastes for gifts:** the likes and dislikes in talk_rules v4 (unchanged, so monster_lines.json still holds).
- **Favor makes everything easier:** StageTerm {hostile 0 (no talk), threatening −10, neutral 0, friendly +10, allied +20}; options need peace ≥ threatening, buy ≥ threatening, dungeon ≥ neutral, loot ≥ friendly.
- Peace success +10 · loot success −10 and the same loot as a kill · stage-up XP once per stage · closed option until the score is back · day cap · bandit deeds. All unchanged.

## 2. Change A: inclinations (the GDD: "inclined to trade, not inclined to give out information")
Each group has one inclined choice (+10 to Chance) and one disinclined choice (−10). On trade/buy, which have no roll, it moves the price instead (see 4).

| Group | Inclined (+10) | Disinclined (−10) |
|---|---|---|
| Cave crawler (mon_1) | peace | loot |
| Ore golem (mon_2) | trade/buy | peace |
| Mine wraith (mon_3) | dungeon | trade/buy |
| Bandits (incl. boss) | trade/buy | dungeon |

## 3. Change B: failures cost by severity (the GDD: "lowers favor according to its severity")
Margin = Roll − Chance (> 0 on failure). **Mild:** margin ≤ 25: the current cost (peace/dungeon −5, loot −10). **Bad:** margin > 25: double (peace/dungeon −10, loot −20). Either way the option closes until the score is back to the score before the try. A drop into hostile means the group attacks on sight (existing rule). LineKind `<choice>_no` (mild) / `<choice>_no_bad` (bad). Bandit deed `offended:bandit` on a bad failure only.

SIMULATED, peace at threatening (success / mild / bad / average favor lost per try):
poor talker (chance 15): .147/.253/.600/−7.3 · average (25): .246/.254/.500/−6.3 · good, CHA16 WIS12 INT13 L3 (49): .489/.256/.255/−3.8.
A charming hero wins more often **and** fails more mildly.

## 4. Change C: Trade, the hero's goods for the group's loot (new choice, no roll)
Needs threatening or above, the option not closed and the group not killed by this hero. The group offers the same item as Buy (`Items[Day % N]`), at ask **P** = the existing Buy price (≥ 1; BuyPct by stage: threatening 150, neutral 125, friendly 110, allied 100).
The hero picks one pack item (not equipped, not gold). Its worth **W** = floor(sell × StagePay% × Taste%), with
- StagePay%: threatening 60 · neutral 80 · friendly 90 · allied 100 (inclined group +10, disinclined −10);
- Taste%: liked category 150 · disliked 50 · other 100.

If W ≥ P: a straight swap, no change given back (the GDD's "less net loot"). If W < P: the hero adds P − W gold; refused, with nothing changed, if the gold is short. Score +0 (trade never lowers favor). XP: 5, once per hero per group, for the first buy **or** trade (other negotiated outcomes grant XP). Buy also gets the inclination: inclined −10 / disinclined +10 points of BuyPct. LineKind `trade` / `trade_short`.

Examples (items.json sell values): crawler at neutral offers a potion, P = 3. The hero gives an iron helm (sell 4, other): W = floor(4×.8×1) = 3, a swap. The hero gives a hatchet (weapon, disliked): W = floor(3×.8×.5) = 1, so the hero pays 2 gold. Golem at friendly (inclined) offers a leather jerkin, sell 5, P = max(shop price, ceil(5×1.00)) (BuyPct 110 − 10 for inclined). The hero gives a mana crystal (magic, liked): W = floor(2×1.0×1.5) = 3, so the hero pays the rest in gold.

## 5. For the Software Engineer (sw-monster-talk)
`EDDTalkChoice::Trade` plus `TalkTrade(group, packItem)`. `talk_rules.json` keys: `inclined {group: choice}`, `disinclined`, `incline_term 10`, `bad_margin 25`, `bad_mult 2`, `trade_stage_pay [0,60,80,90,100]`, `trade_taste {liked 150, disliked 50, other 100}`, `trade_xp 5`. Severity goes in the TalkDo failure branch. FDDTalkResult gets `bBadFail`, `GoldPaid`, `GivenItemId`.

## 6. Test criteria (QA)
1. Over 1,000 peace tries at threatening, a CHA 16 hero succeeds more than a CHA 8 hero with the same stats otherwise (expected about .40 vs .20).
2. Each of level, WIS, INT and a liked gift today raises the shown Chance by the stated amount; favor one stage higher adds +10.
3. Golem peace Chance is 10 lower, and crawler peace 10 higher, than a group with no inclination.
4. A forced roll with margin ≤ 25 costs 5 (peace); margin > 25 costs 10; loot 10/20. The option closes in both cases; the log/LineKind shows `_no` vs `_no_bad`.
5. Trade with W ≥ P: the hero's item leaves the pack, the group's item enters, gold is unchanged, the score is unchanged.
6. Trade with W < P: exactly P − W gold is taken. With less gold than that the trade is refused and nothing changes.
7. Trade/buy XP is paid once per hero per group; a second trade pays 0.
8. Trade is unavailable at hostile, after a kill of that group, and while closed.
9. Clamp: Chance is never below 5 or above 85.

## 7. Open (team, not the lead)
- Inclination names and text for Narrative (`monster_lines.json`: tastes_text, plus new `_no_bad`, `trade`, `trade_short` lines).
- Balance of trade worth vs. the shop's buy price: playtest. Old row 19 in `work/T007/packets/unfinished.md` ("fight and flee only") is out of date.
