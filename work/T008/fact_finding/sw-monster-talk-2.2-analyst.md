**Version:** 1 · **Task:** T008 (inquiry `T008-inquiry-systems-sw-monster-talk-2-2`, piece: negotiate) · **Author:** Development Systems Analyst · **Inputs read:** the inquiry brief; the sw-monster-talk-2 reply (the part about `TalkOffer`); `DDGameStore.h:419`; `DDTalk.cpp:335-375`; `DDGameStore.gen.cpp` (the generated wrapper for `TalkOffer`); `DDWatchers.cpp:528`; `Tests/t008_trade_rules_test.py`; `Tests/dd_moves.py:131-158`; `Saved/Screenshots/T008/t008_trade_rules_test_results.txt`; the UE 5.8 Python plugin's `PyGenUtil.cpp:1152-1199` · **Evidence:** STATIC (I read code and logs; I ran nothing). I wrote no files, as the launch told me.

## Summary
In Python, `talk_offer` does not return three values. It returns two, `(item, price)`, when an offer exists, and `None` when there isn't one. This is in UE 5.8's own Python plugin source (`PyGenUtil.cpp:1161-1171`): if a function returns a bool and also has out parameters, the bool is dropped. A false bool gives `None`, and a true one gives only the out values. The trade test's `offer()` helper expects a tuple of three or more and reads `v[1]` and `v[2]`, so it can never succeed. That explains the rows "c5 offer: talk_offer gave no item" and "c6 short: NOT RUN" in the last results file. They say nothing about the game rule. Blueprint is not affected, and DDTalker is C++ and doesn't call `TalkOffer` at all. The best question: which other tests unpack a bool-plus-out-parameter call the same way, and which "NOT RUN" or "no item" rows are really test bugs?

## What I noticed
- **What Python gets (known, from the engine source).** `PackReturnValues` in `UE_5.8/.../PythonScriptPlugin/Private/PyGenUtil.cpp:1161-1199`: "If we have multiple return values and the main return value is a bool, we return None (for false) or the (potentially packed) return value without the bool (for true)."
  - `TalkOffer` matches that case: it returns a bool, and `OutItem` and `OutPrice` are non-const refs. The generated code confirms it: both are out parameters (flag `0x180`) and `ReturnValue` is a native bool (`DDGameStore.gen.cpp:8109-8111`).
  - So `store.talk_offer(hero_id, group)` gives `(unreal.Name, int)` or `None`. It never gives a three-item tuple, and the bool never shows up in Python.
- **The test's mistake (observed).** `t008_trade_rules_test.py:105-109` reads `if ok and isinstance(v,(tuple,list)) and len(v) >= 3: return str(v[1]), int(v[2])`. With two items that test is always false, so `offer()` always returns `(None, None)`.
  - Lines 157-158 and 189-190 then log "gave no item". That matches results rows 6 and 8.
  - Row 7 (c5, W≥P trade NOT RUN) follows from the same miss.
- **The shared helper has the same problem (observed).** `dd_moves._unpack` (`dd_moves.py:146-153`) returns the first non-bool element of a tuple. If anyone calls `m.ret(m.call(store, "talk_offer", ...))`, they get the item name and lose the price.
  - It handles one-out functions fine (`ResolvePlayerSwing`, `ChooseWait`, `ErrandReport` and the rest give a single value or `None`).
  - Its comment ("may return a tuple; take the struct") assumes the bool comes back too. In 5.8 it doesn't.
- **The game rule probably isn't the cause (inferred).** The test sets the bandit score to 30. `BandOf(30)` = 30/20 = 1, so the `Stage < 1` guard at `DDTalk.cpp:369` passes. `TalkOffer` would still return false if the bandit monster has no drop-table items (`Monster->Items.Num()==0`).
  - I didn't confirm that the bandit has drop items. `DDRules.cpp:868-877` loads them from the monster's drop table, and I didn't find which file holds the bandit row. So "the C++ returns true here" is likely, not known.
- **Blueprint (known, from standard UHT behaviour plus the generated flags).** In Blueprint, `TalkOffer` is one node with a "Return Value" bool pin and two outputs, "Out Item" (Name) and "Out Price" (int). Nothing is dropped. Python's rule is its own and doesn't apply here.
- **DDTalker (observed).** `DDTalker.h/.cpp` doesn't mention `TalkOffer`. Grep finds it only in `DDGameStore.h`, `DDTalk.cpp` and the one test. Inside C++, `TalkCan`, `TalkDo` and `TalkTrade` call it directly with locals (`DDTalk.cpp:410, 437, 489, 628`), so the Python rule can't affect them.

## Patterns
- This looks like a recurring kind of failure: a helper assumes a shape for Python return values that the engine doesn't produce, and the check quietly turns into "INFO / NOT RUN" instead of failing (inferred). The results file still ends "END | PASS". The run looks green while it proves nothing about trade.
- A related pattern: the engineer asked this question *after* writing the test, not before. The answer was on disk the whole time in the engine's plugin source, where a 30-second grep finds it.

## Questions I asked
- *What is the evidence?* I read the engine source rather than forum posts. The web results didn't answer it (see below).
- *What would change if we knew?* The c5 and c6 rows can be trusted once the helper is fixed. Right now they hide whether trade works.
- *Where else is this a problem?* Any function in the project with a bool return and two or more out parameters. `TalkOffer` is the only such function in `DDGameStore.h` today. The others have one out parameter, and `_unpack` happens to handle those.

## What I looked into
- WEB, 2026-12-27, two standard searches: [forum: multiple outputs in a Python ufunction](https://forums.unrealengine.com/t/how-to-specify-multiple-output-values-in-a-python-only-ufunction/136472), [20tab issue 621](https://github.com/20tab/UnrealEnginePython/issues/621), [UE4.26 "ret" thread](https://forums.unrealengine.com/t/ue4-26-python-3-7-functions-as-blueprint-nodes-what-are-the-values-for-ret/210222), [forum: Python HitResult access](https://forums.unrealengine.com/t/is-there-any-way-to-access-unreal-hitresult-properties-in-python/1664661), [UE Python HitResult docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/HitResult). None of them states the bool→None rule; low value. The 20tab plugin is a different, older plugin and doesn't apply.
- STATIC, high confidence: the UE 5.8 engine source quoted above is the authority, and it is the engine this project builds against.

## Proposals
- **PROPOSAL (for the Software Engineer, through the Producer; changes no constraint):** change `offer()` in `t008_trade_rules_test.py` to:
  `ok, v = m.call(store(), "talk_offer", hero(), group)`
  `if ok and isinstance(v, (tuple, list)) and len(v) == 2: return str(v[0]), int(v[1])`
  `return None, None` (where `v is None` means the game said no offer).
  Then re-run, and read c5 and c6 again before believing anything about trade. If c5 still says no item, the next suspect is the bandit's drop items (`Monster->Items`).
  - Alternative: add a small, clearly named UFUNCTION wrapper that returns a struct, such as `FDDTalkOffer {bool bOk; FName Item; int32 Price;}`, so Python and Blueprint both get one value with the same shape. It's a bit more code, but there's no guessing about return shapes.
- **PROPOSAL:** add one line to `dd_moves._unpack`'s comment, or a helper `out_values(v, n)`, recording the 5.8 rule: "bool + out params → None on false, out values only (no bool) on true." That way the next test doesn't repeat this mistake.
- **PROPOSAL:** a check that ends with every interesting row INFO or NOT RUN shouldn't print "END | PASS". It could print "END | INCOMPLETE" instead. This is a test-style choice for QA and the Software Engineer, not a constraint change.

STATUS: done
OUTPUTS: none
ISSUES:
- Software Engineer (next sw-monster-talk brief): fix `offer()` in `Tests/t008_trade_rules_test.py` (it should read `v[0]` and `v[1]` from a two-item tuple, or `None`), then re-run c5 and c6. The current "no item" rows come from the test, not the game.
- Unverified: whether the bandit monster's drop table gives `Monster->Items` any entries. If the fixed test still finds no offer, check the bandit's drop rows in the rules data (owner: Software Engineer or Systems Designer).
- QA and the Software Engineer: other tests may unpack bool-plus-out-parameter calls the same wrong way. Today only `TalkOffer` has two or more out parameters, so the risk is limited, but it will come back with the next such function.
