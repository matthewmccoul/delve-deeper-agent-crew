# Delve Deeper: the AI crew that builds the game

**Play it:** [Download the Windows game from Google Drive](https://drive.google.com/drive/folders/1DBXhbUnVymwxBVlEZ1d-7OmIxIlHe3tm)

1. On the Drive page, click **Download**. The file is too big for Google to scan, so click **Download anyway**.
2. Right-click the ZIP and choose **Extract All**.
3. Open the `DelveDeeper_A7` folder and double-click **DelveDeeperTest.exe**. If Windows says it protected your PC, click **More info**, then **Run anyway**. The game isn't signed, and that is why Windows asks.
4. On the first page: type a name, click **Neutral**, press **+** beside Strength six times to reach 12, click **Warrior**, click **Begin**. You are in town.

Windows 10 or 11, 64-bit, with a graphics card that can run Unreal Engine 5. Nothing to install.

**See what the pipeline made:** you start facing the door of the Adventurers' Hall. Turn left until you see the wooden gate, go through it, and follow the road to the mine, about half a minute's walk. A dragon stands to the left of its arch. Walk right up to him, look down at his feet until "E Talk to Dragon" shows, and press **E**, then again for each line of a knock-knock joke. Right after the punchline, step back a few paces and look up, or you will miss the fire.

**Keys:** WASD and mouse to move and look. Left mouse swings, right mouse blocks. E interacts, F searches, T lights a torch, Tab opens your pack, N the map, Z rests, X flees, 1 to 6 are quick slots. Esc has a Help page.

**Watch the crew make him:** [the run, cut to about eleven minutes](https://drive.google.com/drive/folders/1DBXhbUnVymwxBVlEZ1d-7OmIxIlHe3tm) and [the same recording uncut, 65 minutes](https://drive.google.com/drive/folders/1DBXhbUnVymwxBVlEZ1d-7OmIxIlHe3tm).

![The dragon breathing fire after a joke, in the game](pictures/dragon_fire.jpg)

*The dragon after a punchline, in the Unreal editor, from the QA Tester's film of the recorded run.*

---

## What this is

Delve Deeper is a dark pulp-fantasy, first-person dungeon crawler made in Unreal Engine 5.8. This repository holds the crew of Claude agents that builds it, the records of their work, and the game's source code. It was made for Assignment 7, Complete AI Dev Pipeline.

One human, the lead, directs the work. The Producer is the agent the lead talks to, and it starts all the others: designers, a Software Engineer with coders, an Asset Curator, reviewers, a QA Tester with a test runner, and analysts who watch how the work is going. The game's text, rules, models, sounds and code were made by those agents from the [design document](08_Final_GDD_Extracted.txt).

| Look here | For |
|---|---|
| [`AUDIT.md`](AUDIT.md) | the full audit, with a record beside each claim |
| [`CLAUDE.md`](CLAUDE.md), [`.claude/agents/`](.claude/agents) | the crew's rules and each agent's role |
| [`orchestration/`](orchestration) | the scripts that start agents, build Unreal, test, and count the cost |
| [`work/T009/`](work/T009) | the recorded dragon run: orders, model, jokes, reviews, report |
| [`work/T008/`](work/T008), [`work/T011/`](work/T011) | the full demo, and the change that lets E reach large things |
| [`agent_design/3d_model_pipeline/`](agent_design/3d_model_pipeline) | the guide the crew follows to model, rig and animate |
| [`fact_finders/`](fact_finders) | the research, reading and critical-thinking teams |
| [`game/`](game) | the game's C++, data files, settings and test scripts. The art files are too large for here; they are in the source ZIP handed in with the assignment |

## How a creation reaches the game

The Producer writes a brief. An agent makes the content as a file the game or Unreal can already read: words, rules and places as JSON, models as Python scripts that write a rigged `.glb`. Reviewers approve it or reject it with reasons. The Software Engineer's coders put the JSON in the game's data folder and import the model with an Unreal Python script. A script builds the game, and the QA Tester's runner plays it in the Unreal editor, one step at a time. A packaging script makes the Windows build.

Nobody reformats anything by hand. You can check it yourself: these files in the game are byte-for-byte what the designer agents wrote.

| In the game's `Data` folder | In the crew's records | SHA-256 begins |
|---|---|---|
| `monster_lines.json` | `work/T008/design/monster_lines.json` | `84479abe6545ee33` |
| `hobb_god_lines.json` | `work/T008/design/hobb_god_lines.json` | `15bb44ea9884bb5b` |
| `gods_act.json` | `work/T008/design/gods_act.json` | `a2bdcabd78b6bcde` |
| `bandit_trade_lines.json` | `work/T008/design/bandit_trade_lines.json` | `50c823023a1bfa0f` |

For the dragon: the jokes in `npc_dialogue.json` came from `work/T009/design/dragon_jokes.json`, his place in `town_layout.json` from `work/T009/design/dragon_place.json`, and his model from `work/T009/assets/dragon/dragon.py`, which wrote `dragon.glb`.

## Said plainly

- **The dragon isn't in the design document.** The lead added him to show the pipeline working.
- **He was made in this run.** The modeling guide holds an older example dragon. No agent opened it: all 23 agent records of the run were searched. Of the new script's 189 lines, 16 (8.5%) match the example, and 15 (7.9%) match the blank template that every model starts from.
- **This was the second try.** On Monday morning the crew built a dragon in 22 minutes, then lost hours over whether his fire was exactly 35% see-through. The lead called it a failed run. The full story is in the audit.
- **Most of the video shows the game in the Unreal editor.** The last part, from 10:03, is the packaged Windows build you can download, played by a script.
- **74 models and textures are stand-ins,** the dragon included. Nearly all were made by the project, and they are meant to be replaced.
- **The seven characters who judge you each day** (three gods, three townspeople, the bandits) run on a simple stand-in in this build, not a live AI model.
- **The frame rate isn't capped,** so the game will use most of your graphics card. We measured about 90% on the character page of a laptop with an RTX 4080.
- **Six pieces of the bandits' clothing have a license question.** It is written out in the credits inside the game's ZIP.

---

## Audit and cost

**What the pipeline produced, in this build.** One town and one dungeon floor; character creation with four races, three classes and three alignments; real-time combat, spells, three monster types and a bandit boss; traps, secret doors and a puzzle; negotiation, trading, haggling, rest, death and rescue; the daily judgments; saving; a map; and the dragon with his ten jokes. The [audit](AUDIT.md) lists each piece with the test that showed it working.

**What a person still does.** The lead decides what gets made and gives the word to start. The lead plays the result and says whether it is right. Someone asks for the package to be built, and someone uploads it. For this build, one section of a settings file was also taken out by hand. Automatic packaging after the last approval, and a script to upload it, would remove all but the first two. Those two are meant to stay: the design document asks for human review.

**What we would build differently.** Today a test script finds its own target and judges its own result, so a broken test looks the same as a broken game. One piece took five test runs because the script looked for a character the wrong way, and the game had been right each time. The replacement: before any result counts, the shared test tools ask the game what the hero is looking at, and a wrong answer is reported as a setup fault and never as a failure of the game.

**What it cost.** The recorded dragon run cost **$16.62** for 23 agent runs, start to finish. The dearest single run was the Asset Curator modeling the dragon, at $3.86. By role, the Development Systems Analyst cost the most, at $4.54. Everything in this build cost **$337.79** across 1,125 finished runs. In that total the QA Tester was the dearest role, at $122.80. These are token counts at list price. Much of the work ran inside a monthly subscription, so this is not money billed. Left out: runs that were stopped, the Producer's own chat, the Status Checker, and the fact-finders.

**Could a solo developer afford it?** Yes, with care about the checking. Making the dragon cost $8.59, and checking and analyzing him cost $8.03. Across the whole build, about two thirds of the cost was testing, reviewing and analysis. Making things is cheap. Using the most expensive model to check everything is what a small team would have to ration.

**One change that cut the cost.** Haiku 5.5 charges five times as much for a request over 100,000 tokens. *Before,* runs kept their whole history: 214 of 545 requests went over that line, and 41 runs cost $8.05, of which at least $5.60 was the higher rate. *After,* each run's history is compacted at about 80,000 tokens: one request in 43,652 went over, and 1,899 runs were billed $118.62, all at the lower rate.
