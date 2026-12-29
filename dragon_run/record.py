"""Records the whole screen (picture only, no sound) into C:\\Users\\matth\\Videos\\dragon_run until STOP_RECORDING appears beside this script.
Two-minute parts, so a crash can cost two minutes at most; if the recorder stops by itself it is started again. At the end the parts are joined."""
import datetime, pathlib, subprocess, sys, time
import imageio_ffmpeg
HERE = pathlib.Path(__file__).resolve().parent
STOP, OUT = HERE / "STOP_RECORDING", pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\matth\Videos\dragon_run")
FF, NAME = imageio_ffmpeg.get_ffmpeg_exe(), datetime.datetime.now().strftime("%Y-%m-%d_%H%M%S")
PARTS = OUT / (NAME + "_parts"); PARTS.mkdir(parents=True, exist_ok=True)
STOP.unlink(missing_ok=True)
n = quick = 0
stopping = False
while not stopping and quick < 10:
    n += 1; began = time.time()
    # the first way is smoother; the second is the plainer one, used if the first will not run
    grab = ["-f", "lavfi", "-i", "ddagrab=framerate=30", "-vf", "hwdownload,format=bgra"] if quick < 3 else ["-f", "gdigrab", "-framerate", "30", "-i", "desktop"]
    p = subprocess.Popen([FF, "-hide_banner", "-loglevel", "error", *grab, "-c:v", "libx264", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p",
                          "-g", "60", "-f", "segment", "-segment_time", "120", "-reset_timestamps", "1", str(PARTS / f"{n:02d}_%03d.mp4")],
                         stdin=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)
    print(f"RECORDING since {datetime.datetime.now():%I:%M:%S %p}", flush=True)
    while p.poll() is None and not STOP.exists():
        time.sleep(0.5)
    if STOP.exists():
        stopping = True
        if p.poll() is None:
            p.stdin.write(b"q"); p.stdin.flush(); p.wait(30)
    else:
        quick = quick + 1 if time.time() - began < 20 else 0
        print(f"RECORDER STOPPED BY ITSELF (code {p.returncode}); starting it again", flush=True)
        time.sleep(1)
good = [f for f in sorted(PARTS.glob("*.mp4")) if subprocess.run([FF, "-v", "error", "-i", str(f), "-frames:v", "1", "-f", "null", "-"], capture_output=True).returncode == 0]
(PARTS / "list.txt").write_text("".join(f"file '{f.name}'\n" for f in good), encoding="utf-8")
whole = OUT / (NAME + ".mp4")
r = subprocess.run([FF, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(PARTS / "list.txt"), "-c", "copy", str(whole)], capture_output=True, text=True)
STOP.unlink(missing_ok=True)
print(f"SAVED {whole} ({whole.stat().st_size // 1024} KB, {len(good)} parts)" if r.returncode == 0 else f"PARTS KEPT, not joined: {PARTS} {r.stderr}", flush=True)
