task: T008
agents: development-software-engineer
---
Only for the job sw-fixed-walls (any other job: skip this). An addition from the Producer to item 5 of your brief, the fixed viewpoint for the speed test. With `-DDPerfView`, after `DDEVENT perf_view_ready` the game waits `-DDPerfWarm=<seconds>` (default 15), runs the console command `csvprofile start`, runs for `-DDPerfSeconds=<seconds>` (default 30), runs `csvprofile stop`, writes `DDEVENT perf_view_done`, waits until the CSV file is written, and closes the game. It must work with `UnrealEditor.exe <project> DemoLevel -game -windowed -ResX=1920 -ResY=1080`. In your report give one exact command line that you ran and the CSV file it made. This note ends when sw-fixed-walls ends.
