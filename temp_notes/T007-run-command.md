task: T007
agents: all
---
Run the crew's Unreal commands in their short form, from the crew folder you start in: `orchestration/unreal_test.sh <script>.py`, `orchestration/unreal_build.sh`, `orchestration/unreal_shot.sh <label>`. The same command with the full folder path in front is refused with "requires approval", because only the short form is on the allowed list. One command at a time: no `&&`, `;`, `|` or `2>&1`. This note ends with T007.
