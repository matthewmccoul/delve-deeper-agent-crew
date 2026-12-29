piece: in-data
Task: T009. Piece: in-data.

Goal: put the dragon's jokes and its place into the game's data, so the dragon stands beside the dungeon entrance and tells knock-knock jokes. Two JSON edits; both files must stay valid JSON.

Files to read:
- work/T009/design/dragon_jokes.json (10 jokes, each {"setup", "punchline"})
- work/T009/design/dragon_place.json (one layout entry, a single line)

Files to write (the only ones):
- /mnt/c/src/a7_submission/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json
- /mnt/c/src/a7_submission/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/town_layout.json

Exact changes:
1. npc_dialogue.json: append one new object as the LAST element of the top-level "npcs" array (after the "bandit_boss" entry; add the comma after the previous element). The object is:
   {"id": "dragon", "name": "Dragon", "subjects": [], "jokes": [ ...all 10 objects from dragon_jokes.json, copied byte for byte, same order... ]}
   Match the file's existing indentation style. Touch no other entry.
2. town_layout.json: insert the single line from dragon_place.json, exactly as written there, into the "pieces" array as a new line directly after the line whose id is "mysterious_figure" (line 34). Keep the comma style of the neighbouring lines (each piece line ends with a comma unless it is the last). Touch no other line.

Do not touch any other file. Do not build Unreal. Do not use the Edit tool on a whole-file rewrite of these large files: use small, exact Edit insertions.

Acceptance checks (run each):
orchestration/run_check.sh python3 -c "import json;d=json.load(open('/mnt/c/src/a7_submission/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/npc_dialogue.json',encoding='utf-8'));e=[n for n in d['npcs'] if n['id']=='dragon'];print(len(e),len(e[0]['jokes']))"
  (expected: 1 10)
orchestration/run_check.sh python3 -c "import json;d=json.load(open('/mnt/c/src/a7_submission/DelveDeeperTest/Plugins/DelveDeeperContent/Content/Data/town_layout.json',encoding='utf-8'));print([p for p in d['pieces'] if p['id']=='dragon'])"
  (expected: the dragon entry, pos [1350, 11400, 0], yaw 200)

Stop limits: if you would need to read any other file, stop and report TOO-LARGE. Stop after 20 turns.
End with STATUS, OUTPUTS, ISSUES.
