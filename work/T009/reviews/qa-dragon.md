version 2 | T009 | development-qa-tester | review of piece: dragon (the fire, looked at again) | status: approve
Inputs read: work/T009/briefs/T009-qa-dragon-2.md, version 1 below, the hands runs `20261229T065410Z` and `20261229T065911Z`.

## What the lead wanted
After the punchline, the dragon waits about 2 seconds and breathes see-through fire up into the air.

## What I saw
- **The fire is there.** I missed it in version 1. In `work/unreal_logs/hands/20261229T065410Z/film_006_09.jpg` there is a tall, thin orange-red plume rising straight up from his open mouth, with the grey rock showing through its edges. It starts in `film_006_08.jpg`, the frame before. So it's see-through, it's fire, and it goes up into the air, after the punchline, as the lead asked. Because it is orange against grey rock, it's easy to notice from a few metres back.
- **The player-view run** (`work/unreal_logs/hands/20261229T065911Z/`, GIF `hands.gif`): the joke ran to the punchline ("Ember-ber when you could just walk past a dragon? Neither do I!") with no walking. The runner stood 250 cm away, in E reach. From there, looking up 35 degrees shows his wing, his back and the rock (`look_006.jpg`, `look_007.jpg`, `film_006_13.jpg`). His head is above and behind that view, so no fire shows in that run. A player standing that close has to look up further or take a step back to see the breath. A player who stands back a little, or looks up at the dragon's face as he talks, sees it.
- No new errors. `stop` printed only the two known warnings: the NVIDIA TSR 16-bit notice, and the DeprecationWarning at `Tests/hands_play.py:148`.

## Is this what we wanted?
**Yes.** A dragon by the entrance tells a knock-knock joke, one line per E press, and then breathes a see-through plume of fire into the air. What's rough is that standing right at his flank, the breath happens out of view. That's a placement detail, not something missing, and I've put it in ISSUES.

## Pictures of the fire for the Style Guide Agent
- `work/unreal_logs/hands/20261229T065410Z/film_006_09.jpg`: the best one, the plume over his head, whole body in view.
- `work/unreal_logs/hands/20261229T065410Z/film_006_08.jpg`: the breath starting, with motion blur.

No test tools were changed.

---

version 1 | T009 | development-qa-tester | review of piece: dragon | status: needs-revision
Inputs read: work/T009/briefs/T009-qa-dragon.md, work/T009/software_report_sw-dragon-in.md, orchestration/hands.py (top), the hands runs below.

## What the lead wanted
A new dragon next to the dungeon entrance, clear of the arch, who tells a knock-knock joke one line per E press and then, about 2 seconds after the punchline, breathes see-through fire up into the air.

## What I saw (two hands runs, project C:\src\a7_submission\DelveDeeperTest)
Run 1: `work/unreal_logs/hands/20261229T065106Z/`. Run 2, the fire look: `work/unreal_logs/hands/20261229T065410Z/`.

Works:
- **The dragon.** He is a new, clear dragon: black body, yellow belly, wings, spines, claws and horns. He stands to the side of the open ground, away from the mine entrance on the right (`20261229T065106Z/look_004.jpg`).
- **The joke.** Each E press gives the next line, in the order the lead gave, and the prompt reads "E Talk to Dragon" and then "E Go on":
  - run 1: "Knock knock!", "Who's there?", "Ember", "Ember who?", "Ember-ber when you could just walk past a dragon? Neither do I!" (`20261229T065106Z/look_009.jpg`, `look_010.jpg`);
  - run 2: "Claws", "Claws who?", "Claws the door, you're letting the heat out!" (`20261229T065410Z/look_006.jpg`).
  So the jokes vary, and a sixth E starts a new one (`20261229T065106Z/look_011.jpg`).
- **His idle.** He idles without any fire showing.

Doesn't work:
- **No fire.** In run 2 the punchline, a step back with the view tilted up, and two more waits all went into one order. That gave about 11 seconds of film with his whole body, his head and the air above him in plain view against the rock: `20261229T065410Z/look_006.jpg` to `look_009.jpg`, and `film_006_*.jpg` to `film_009_*.jpg`. His head lifts a little (`film_006_16.jpg`), but no flame shows in any frame, faint or strong. The Software Engineer's report says no one had seen the fire by eye either.

## Is this what we wanted?
**No, not yet.** The dragon and the joke are what the lead asked for. But the payoff, fire breathed into the air after the punchline, isn't something a player would see.

### Steps that show it
1. Start in town and walk to the dragon (he is left of the mine entrance). Stand within E reach.
2. Press E five times, until the punchline.
3. Step back a couple of metres and watch his head and the sky or rock above it for 10 seconds.

You see the head lift a little, and no fire. Log: `work/unreal_logs/test_hands_play_20261229T065410Z.log`. No new errors, only the two known warnings: the NVIDIA TSR 16-bit notice, and the DeprecationWarning in the hands' own `Tests/hands_play.py:148`.

Owner: the Software Engineer, with the Asset Curator if the flame meshes are at fault. Two possible causes, and I can't tell which from the pictures: the flame stays hidden during the breath clip (the joint-scale hide used in Idle may never be undone), or the flame is drawn so faintly that it can't be seen at all against rock. "See-through" still has to be visibly fire.

## Pictures for the Style Guide Agent
- Whole body, side on: `work/unreal_logs/hands/20261229T065106Z/look_004.jpg`, `work/unreal_logs/hands/20261229T065410Z/look_006.jpg`.
- Close up, with the dialogue: `work/unreal_logs/hands/20261229T065106Z/look_010.jpg`.
- GIFs: `work/unreal_logs/hands/20261229T065106Z/hands.gif`, `work/unreal_logs/hands/20261229T065410Z/hands.gif`.
- There is no fire picture yet.

No test tools were changed.
