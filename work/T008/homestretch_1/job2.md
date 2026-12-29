Demo_Homestretch_review #1, mission 2: What the game-rule code actually does
team: squad
What to find out: for each GDD rule, find whether the code carries it out and where (file and function). The rules to check:
- XP cap at one point below the second level up, applied on a successful rest;
- choosing which class earns XP; taking a second class; highest-value rule for multiple classes;
- skill point per level, up to race maximums;
- rest restores 10 + Constitution HP, and dungeon ambush cancels the benefits;
- flee: one free attack each, and very low XP;
- negotiation outcomes, with XP once per stage per group;
- haggle once per day;
- healer heals afflictions for gold; revival with a chance to lose Constitution or die for good;
- magic key opens one lock once;
- four door types; three trap effects; search formula inputs;
- gear and gold stay with the body; Wait runs one update for the whole wait;
- autosave and its contents; backups;
- seven watchers on stand-in code with room left for an API, and score bands of 20;
- boss toll by standing; any way down the descent wins;
- hotbar, message log, help menu.

Mark anything stubbed, hard-coded, or present in a menu but not wired up.
What to make from it: a table with these columns: rule | in code? (yes / partial / no / stub) | where | what is missing. Then a list of code paths that look unreachable from normal play (test-only entry points, for example `DDTestInput.cpp`).

The text is the files given. Times in records are US Eastern unless marked UTC, which is five hours ahead.
