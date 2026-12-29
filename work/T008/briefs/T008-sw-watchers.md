piece: watchers
The project is `/mnt/c/src/a8_freeform_unreal/DelveDeeperTest/`, code in `Source/DelveDeeperTest/`. This is a short job, made to fit your room. Start changing files within your first few steps. Read only what is named here.

Hobb is judged each night by `DDWatchers` (joined in the job before; its reply says where). Make it all seven, as `work/T008/design/watchers.md` sections 1 to 5 and 7 describe: Hobb, the shopkeeper, the Mysterious Figure, three gods and the bandit crew.

The AI Integration Engineer asked whether a stand-in could quietly turn into a made-up rule (`work/T008/fact_finding/consult-ai-integration-engineer.2-ctp.md`, "Conclusion"). It can, so every stand-in answer stays marked STAND-IN in the log, and its numbers stay in the data, marked PROPOSAL.

The judging itself is already written by the AI Integration Engineer: `DDWatchersAll.h` and `.cpp` are in the project's code folder, switched off by an `#if 0` at the top and an `#endif` at the end so they could not stop anyone's build. Take those lines out. Nobody has compiled them yet. Their log category has the same name as the one in `DDWatchers.cpp`; call it `LogDDJudge`. `DDGameStore.cpp` and `DDSeer.cpp` show how JSON is read and written in this project.

1. Copy the data in `work/T008/design/watchers.json` to the project's data folder beside `rules.json`, over the older one. Add what the older one had and this one lacks.
2. Where Hobb is judged today, call `DDJudge::Judge` for all seven, each once for each passing of days, and saves each score with the hero it is about.
3. Write down the deeds that are missing and easy: sold, bought, an errand done or failed, a rest in the dungeon, an attack on the crew, a gift to it. One line where each happens.
4. The brain stays the stand-in. Keep the place for Anthropic's as it is: read from the environment, never from a file, no key anywhere, no call made.
5. A god acts by how it stands toward the hero that night, and no longer only when the stage has just changed: friendly or allied gives one favour, threatening or hostile one disfavour, neutral nothing. In `DDWatchersAll.cpp`, step 5 of the judging, take out `&& NewStage != OldStage`. Build the two actions that need least first: a check a little easier or harder, and a named item carried by one creature until it is killed (never on the floor, never in the hero's pack). Leave the rest named and switched off in the data.

It builds with `orchestration/unreal_build.sh`, EXIT=0. If your room runs out, stop and say how far you came.

**What a watcher knows** is built through its own list of deeds in `watchers.json`, and nothing more: a deed that is not on the list never reaches them. The Systems Analyst points out that most of those deeds are not written down by the game yet, and until they are, no watcher can notice anything. So part 3 matters as much as part 2.

Build it, have it looked at once by everyone who needs to look, and ask when you are unsure. Asking never means stopping. We are smarter together.
