## Summary
The empty-stock check refused the fourth potion buy, and that check posts a line. The silent early return didn't cause it. QA saw nothing because shop lines never go to the editor log that QA's script reads. They only go to the on-screen message list. Nobody has confirmed with a picture that the line appears on the screen.

Version 1 · task T008-inquiry-systems-sw-purse-taken-1 · development-systems-analyst · Evidence: STATIC (code read) and EXECUTED (QA's existing log, read by me; I ran nothing).
Inputs read: the inquiry brief, `T008-sw-purse-taken.md`, the sw-purse-taken reply, `qa_report_qa-road-purse.md`, the QA editor log and results file for run 1, `DDGameStore_World.cpp:688-750`, `DDGameStore.cpp:1315-1323`, `DDServiceTown.cpp:16-49`, `DDDemoHUD.cpp:60-81`, `t008_road_purse_test.py:372-387`, and the `shop_nothing_left` line in `words.json:108`.

## What I noticed
- **The silent return didn't cause it (observed).** `ShopBuy` returns without a word only when there's no game, no character, a dead character, or a character outside Town (`DDGameStore_World.cpp:691`). The editor log for run 1 shows three `DDEVENT purchase c1 bought con_potion for 3` lines (editor.log:2363, 2453, 2543), less than a second before the fourth buy failed (2589). Same hero, alive, in town. None of those conditions changed in between.
- **The fourth buy hit the stock check (observed, from code and data).** `shop_stock.json` sells `con_potion` at qty 3 with no restock (QA report line 81). The fourth call therefore reaches `!Line || Line->Qty <= 0` (line 696) and calls `Say("shop_nothing_left")` (line 700). Gold went 11→11, which also rules out the not-enough-gold branch.
- **Why no line was in the log (observed).** `Say` only does `OnMessage.Broadcast(...)` (`DDGameStore.cpp:1322`). It never writes to `LogDDEvent` or `UE_LOG`. Only a successful buy writes to the editor log (`LogEvent("purchase", ...)`, line 746). QA's test calls `shop_buy` straight from Python (script line 378) and reads `editor.log`. So no refusal line, of any kind, could ever show up there. The test also records only the call's `False` return, not the message.
- **Where the line goes (observed).** `ADDDemoHUD::OnStoreMessage` adds every `OnMessage` line to the HUD message list (`DDDemoHUD.cpp:72-81`), and the HUD binds to the store while it draws (line 676). So in play, the line should reach the on-screen log. This is **likely, not confirmed**: no screenshot was taken at the refusal, and I found no `02_potions` picture in that run's folder.
- **A wording problem I noticed in passing (STATIC).** The line reads "That's the last of {item}. Come back later." (`words.json:108`). It sounds like something said when you buy the last one, and "come back later" promises a restock the data rules out. The Narrative Designer owns that text. I'm not judging balance here.
- **The comment at `DDServiceTown.cpp:41-42` is accurate**: every refusal branch posts a line. Only the silent guard posts nothing. A player who isn't in town can't reach the shop page anyway.

## Patterns
This is the second kind of "the test couldn't see it" I've seen in T008. The chest test passed while the chest was 100 times too big (the giant-chests note). Here, the absence of a line was read as "no message" when the test had no way to see messages at all. I infer a common cause: the tests check what is easy to read (return values, `DDEVENT` lines) rather than what the player sees (the HUD feed). The engineer's FACT-FINDERS question was a good one. It named both possibilities instead of assuming one.

## Questions I asked
- *Where* would this line be visible, and where was QA looking? These are two different places, and that mismatch is the whole answer.
- *What* evidence would prove it either way? A picture of the HUD after a refused buy, or a `DDEVENT` line for the message. Neither exists yet.

## Questions for the developer
- Should player-facing store lines (`OnMessage`) also be written to the editor log, so scripted tests can see them? Doing this would be a small engineering choice, not a rule change.

## Proposals
- **PROPOSAL (Software Engineer, small):** in `UDDGameStore::Say`, and in the two direct `OnMessage.Broadcast` calls in `ShopBuy`, also call `LogDDEvent("say", Line)`. Every message the player sees would then also appear in the editor log, and tests could check it. Alternative: QA confirms with one screenshot of the shop page after a fourth potion buy, and no code changes. No constraint or authority change.
- **PROPOSAL (Narrative Designer):** reword `shop_nothing_left` so it reads as a refusal and doesn't promise a restock, e.g. "No {item} left." This changes no rule.

STATUS: done
OUTPUTS: none
ISSUES: Nobody has checked on screen that `shop_nothing_left` appears in the HUD message list after a refused buy (owner: QA, one screenshot); whether to also write store messages to the editor log so tests can see them (owner: Software Engineer, proposal above); `shop_nothing_left` wording says "come back later" though the shop never restocks (owner: Narrative Designer).
