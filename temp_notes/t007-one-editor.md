task: T007
agents: development-software-engineer, development-qa-tester
---
Several runs share one Unreal project tonight. When a build fails only at the end because `UnrealEditor.exe` holds the project's DLL, or the editor is busy, another run is using the editor for a minute. It is not a fault and not for the user to solve: wait with `sleep 60` and try again, up to ten times. Never close an editor that you did not open. Ends with T007.
