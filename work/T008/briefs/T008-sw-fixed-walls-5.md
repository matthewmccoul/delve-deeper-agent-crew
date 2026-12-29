piece: fixed-walls

The Producer ran your round 4 view at 8:17 PM Eastern (`C:\src\a8_package\perf8\20261227-201718\run1.log`). Your guard did its job: `perf_view_error no_torch_in_view room=c_11_5 yaw=90 pieces=30`. The floor has 115 torch lights, and the Producer found why none count, in the code:

The torch flicker in `ddfloor_torches.cpp` (about lines 700 to 722) sets each light's intensity to `BaseIntensity * Scale * F * Fade`, and `Fade` is 0 for every torch farther from the camera than `TorchCullDistance`. When `PrepareHero` picks the room, the hero is not on the floor yet, so every torch light has intensity 0. `LightComp->Intensity > 0.f` in `DDPerfView.cpp` then throws all 115 away.

One change: count every registered wall torch light, whatever its intensity is at that moment. They light up when the hero stands near them. Leave the torch code itself alone. Do not count the hero's own hand torch, and keep a light far from any room from counting (the room box already does that). Correct the comment above it.

Change nothing else. Files: `Source\DelveDeeperTest\DDPerfView.cpp` in `C:\src\a8_freeform_unreal\DelveDeeperTest`, and a "Round 5" section in `work/T008/software_report_sw-fixed-walls.md`. Build once. You cannot start a `-game` session: the Producer runs the view when you report "built". When in doubt, lean on the fact-finders. Asking never means stopping. We are smarter together. Stop limit: 1800 seconds. End with STATUS, OUTPUTS and ISSUES.
