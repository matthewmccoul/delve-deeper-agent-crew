#!/usr/bin/env python3
# Prints the permission rules that keep one agent out of the other agents' compaction folders (invoke_agent.sh uses them).
# Usage: compaction_deny.py <agent> <ctx-root>
# Each other agent's folder gets Read, Edit and Write denied by absolute path. The Producer gets none: it reads every folder.
import glob
import json
import os
import sys

agent, root = sys.argv[1], sys.argv[2]
if agent == "development-producer":
    print("")
    sys.exit(0)
crew = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
names = {k for k in json.load(open(os.path.join(crew, "orchestration", "allowlists.json"), encoding="utf-8")) if not k.startswith("_")}
for f in glob.glob(os.path.join(crew, "agent_design", "development_candidates", "*.md")) + glob.glob(os.path.join(crew, ".claude", "agents", "*.md")):
    names.add(os.path.basename(f)[:-3])
names.discard(agent)
base = "//" + root.lstrip("/")
rules = []
for other in sorted(names):
    for tool in ("Read", "Edit", "Write"):
        rules.append("%s(%s/*/%s/**)" % (tool, base, other))
print(" ".join(rules))
