"""The hands: play the game one small order at a time, and see what each order did. For the QA Tester's test runner.

    python3 -I orchestration/hands.py start                       opens the game, in town (it waits its turn for the editor)
    python3 -I orchestration/hands.py do "go to hobb 700"         one order, or a few with commas between them
    python3 -I orchestration/hands.py do "look up 20, wait 3"
    python3 -I orchestration/hands.py stop                        closes the game, makes the GIF, prints new errors

After every order it prints the path of ONE picture: the view now, large, with the moments on the way there in small above it.
It also prints what the dot is on, the words on the screen, and what was said. The game stands still between orders, so take the time to look.

The orders:
    go to NAME DISTANCE          stand that many cm in front of the thing, facing it (E reaches 280; 700 or more shows all of something big)
    forward / back / left / right SECONDS      walk, at most 2 seconds; one second is about 15 feet
    turn left / turn right DEGREES
    look up / look down DEGREES
    face X Y                     look straight at that spot in the large view (0 0 is its top left, the middle is 466 371, 932 742 is the bottom right)
    press E                      also SPACE, R, T
    wait SECONDS                 at most 5; the game goes on, and is filmed

If something is too high, look up. If something is cut off, step back. No script is needed for that.
The game closes by itself when no order has come for 4 minutes. By the Producer, December 29, 2026."""
import glob, json, os, re, shutil, subprocess, sys, time
from PIL import Image

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
conf = dict(x.strip().split("=", 1) for x in open("orchestration/unreal_project.conf", encoding="utf-8") if "=" in x and not x.startswith("#"))
repo = conf["REPO_WIN"].replace("\\", "/")
PROJECT = "/mnt/" + repo[0].lower() + repo[2:] + "/" + conf["PROJECT_REL"]
RUN, SHOTS = PROJECT + "/Saved/hands", PROJECT + "/Saved/Screenshots/T008/"
OUT = "work/unreal_logs/hands"


def state():
    try:
        return json.load(open(RUN + "/state.json"))
    except Exception:
        return None


def running(s):
    return bool(s) and os.path.exists("/proc/%d/cmdline" % s["pid"]) and b"unreal_test" in open("/proc/%d/cmdline" % s["pid"], "rb").read()


def view(name):
    """The game's own view, cut out of the editor window."""
    for _ in range(40):
        try:
            im = Image.open(SHOTS + name + ".png"); im.load(); break
        except Exception:
            time.sleep(0.1)
    else:
        return None
    w, h = im.size
    return im.convert("RGB").crop((round(w * 289 / 1536), round(h * 134 / 912), round(w * 1222 / 1536), round(h * 876 / 912))).resize((932, 742), Image.LANCZOS)


def show(s, n, a):
    ims = [i for i in map(view, a["frames"]) if i]
    if ims:
        for k, i in enumerate(ims):
            i.resize((466, 371)).save("%s/film_%03d_%02d.jpg" % (s["out"], n, k), quality=85)
        way = ims[:-1]
        way = [way[round(k * (len(way) - 1) / 3)] for k in range(4)] if len(way) > 4 else way
        sheet = Image.new("RGB", (932, 742 + (190 if way else 0)))
        for k, i in enumerate(way):
            sheet.paste(i.resize((229, 182)), (k * 234, 0))
        sheet.paste(ims[-1], (0, 190 if way else 0))
        path = "%s/look_%03d.jpg" % (s["out"], n); sheet.save(path, quality=88)
        print("picture:", path)
    else:
        print("no picture came out of this one")
    if a.get("why"): print(a["why"])
    q = lambda t: "%s (%s), %s feet away" % tuple(t)
    print("your dot is on:", q(a["look"]) if a.get("look") else "nothing with a name")
    by = [t for t in a.get("passed") or [] if not a.get("look") or t[0] != a["look"][0]]
    if by: print("on the way it passed over:", "; ".join(map(q, by)))
    print("words on the screen to press:", a.get("prompt") or "none")
    for who, words in (a.get("said") or {}).items():
        if s["said"].get(who) != words: print("%s said: %s" % (who, words))
    s["said"] = a.get("said") or {}


def parse(text):
    acts = []
    for a in re.split(r"[;,\n]", text):
        a = a.strip(" .").lower()
        if not a: continue
        v = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", a)]
        if a.startswith("go to "):
            g = re.match(r"go to (.+?)(?:\s+(\d+(?:\.\d+)?)(?:\s*cm)?)?$", a); acts.append(["goto", g[1], float(g[2] or 250)])
        elif a.startswith("turn"): acts.append(["yaw", min(v[0] if v else 45, 180) * (-1 if "left" in a else 1)])
        elif a.startswith("look"): acts.append(["pitch", min(v[0] if v else 15, 80) * (1 if "up" in a else -1)])
        elif a.startswith("face") and len(v) >= 2: acts.append(["aim", min(v[0], 932) / 932, min(v[1], 742) / 742])
        elif a.startswith("press") and a.split()[-1] in ("e", "r", "t", "space"): acts.append([{"space": "SpaceBar"}.get(a.split()[-1], a.split()[-1].upper()), 0])
        elif a.startswith("wait"): acts.append(["wait", min(v[0] if v else 1, 5)])
        elif a.split()[0] in ("forward", "back", "left", "right"):
            acts.append([{"forward": "W", "back": "S", "left": "A", "right": "D"}[a.split()[0]], max(0.1, min(v[0] if v else 1, 2))])
        else: sys.exit("I don't know the order '%s'. The orders are at the top of orchestration/hands.py." % a)
    return acts or sys.exit("There was no order in that.")


def answer(s, n, limit):
    t = time.time()
    while not os.path.exists("%s/answer_%d.json" % (RUN, n)):
        if not running(s): sys.exit("The game has closed. What it printed is in %s/unreal.txt" % s["out"])
        if time.time() - t > limit: sys.exit("The game did not answer. What it printed is in %s/unreal.txt" % s["out"])
        time.sleep(0.1)
    return json.load(open("%s/answer_%d.json" % (RUN, n)))


def start():
    if running(state()): sys.exit("The hands are already in the game. Go on with 'do', or 'stop' them first.")
    shutil.rmtree(RUN, ignore_errors=True); os.makedirs(RUN)
    for f in glob.glob(SHOTS + "hands_*.png"): os.remove(f)
    out = OUT + "/" + time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()); os.makedirs(out)
    p = subprocess.Popen(["bash", "orchestration/unreal_test.sh", "hands_play.py"], stdin=subprocess.DEVNULL, stdout=open(out + "/unreal.txt", "w"),
                         stderr=subprocess.STDOUT, start_new_session=True, env={**os.environ, "DD_UNREAL_TIMEOUT_S": "1750"})
    s = {"pid": p.pid, "out": out, "n": 0, "said": {}}
    json.dump(s, open(RUN + "/state.json", "w"))
    show(s, 0, answer(s, 0, 4200)); json.dump(s, open(RUN + "/state.json", "w"))


def do(text):
    s = state()
    if not running(s): sys.exit("The game is not open. Use 'start' first.")
    acts = parse(text); s["n"] += 1; n = s["n"]
    json.dump(s, open(RUN + "/state.json", "w"))
    json.dump({"acts": acts}, open("%s/order_%d.tmp" % (RUN, n), "w")); os.replace("%s/order_%d.tmp" % (RUN, n), "%s/order_%d.json" % (RUN, n))
    show(s, n, answer(s, n, 90)); json.dump(s, open(RUN + "/state.json", "w"))


def stop():
    s = state() or sys.exit("The hands were never started.")
    open(RUN + "/STOP", "w").close()
    t = time.time()
    while running(s) and time.time() - t < 180: time.sleep(0.5)
    film = [Image.open(f) for f in sorted(glob.glob(s["out"] + "/film_*.jpg"))]
    if film:
        film[0].save(s["out"] + "/hands.gif", save_all=True, append_images=film[1:], duration=333, loop=0)
        print("the whole play, as a GIF:", s["out"] + "/hands.gif", "(%d frames)" % len(film))
    text = open(s["out"] + "/unreal.txt", errors="replace").read()
    print(text[text.find("--- warnings and errors"):][:3000] if "--- warnings and errors" in text else "The game is still closing; its log lines come in %s/unreal.txt" % s["out"])


if __name__ == "__main__":
    if sys.argv[1:] == ["start"]: start()
    elif len(sys.argv) >= 3 and sys.argv[1] == "do": do(" ".join(sys.argv[2:]))
    elif sys.argv[1:] == ["stop"]: stop()
    else: print(__doc__)
