"""Usage: media.py sidebyside <frames_dir> <out.mp4> <prefix>=<label> [...] [--fps 60] [--loops 3]
       media.py sequence <pattern e.g. dir/frame.%04d.png> <out.mp4> [--fps 24] [--loops 1]"""
import glob
import os
import shutil
import subprocess
import sys
import tempfile

FONT = "C:/Windows/Fonts/malgunbd.ttf"


def ffmpeg():
    found = shutil.which("ffmpeg")
    if found:
        return found
    pattern = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg*", "*", "bin", "ffmpeg.exe")
    matches = sorted(glob.glob(pattern))
    if not matches:
        raise FileNotFoundError("ffmpeg not found (winget install Gyan.FFmpeg)")
    return matches[-1]


def _escape(path):
    return path.replace("\\", "/").replace(":", "\\:")


def side_by_side(frames_dir, out_path, panels, fps=60, loops=3):
    frame_count = len(glob.glob(os.path.join(frames_dir, f"{panels[0][0]}_*.png")))
    tmp = tempfile.mkdtemp(prefix="sbs_")
    cmd = [ffmpeg(), "-y", "-hide_banner", "-loglevel", "error"]
    chains = []
    for i, (prefix, label) in enumerate(panels):
        cmd += ["-framerate", str(fps), "-i", os.path.join(frames_dir, f"{prefix}_%04d.png")]
        label_file = os.path.join(tmp, f"label{i}.txt")
        with open(label_file, "w", encoding="utf-8") as f:
            f.write(label)
        chains.append(f"[{i}:v]drawtext=fontfile='{_escape(FONT)}':textfile='{_escape(label_file)}':"
                      f"x=24:y=22:fontsize=30:fontcolor=white:box=1:boxcolor=black@0.55:boxborderw=12[p{i}]")
    stack = "".join(f"[p{i}]" for i in range(len(panels)))
    graph = ";".join(chains) + f";{stack}hstack=inputs={len(panels)},loop=loop={loops - 1}:size={frame_count}:start=0,format=yuv420p[out]"
    cmd += ["-filter_complex", graph, "-map", "[out]", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
            "-r", str(fps), "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    return out_path


def sequence(pattern, out_path, fps=24, loops=1):
    count = len(glob.glob(pattern.replace("%04d", "????")))
    cmd = [ffmpeg(), "-y", "-hide_banner", "-loglevel", "error", "-framerate", str(fps), "-i", pattern,
           "-vf", f"loop=loop={loops - 1}:size={count}:start=0,format=yuv420p",
           "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-r", str(fps), "-movflags", "+faststart", out_path]
    subprocess.run(cmd, check=True)
    return out_path


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] not in ("sidebyside", "sequence"):
        raise SystemExit(__doc__)
    opts = {"--fps": 60 if args[0] == "sidebyside" else 24, "--loops": 3 if args[0] == "sidebyside" else 1}
    rest = []
    it = iter(args[1:])
    for a in it:
        if a in opts:
            opts[a] = int(next(it))
        else:
            rest.append(a)
    if args[0] == "sequence":
        print(sequence(rest[0], rest[1], opts["--fps"], opts["--loops"]))
    else:
        frames_dir, out_path, specs = rest[0], rest[1], rest[2:]
        panels = [tuple(s.split("=", 1)) for s in specs]
        print(side_by_side(frames_dir, out_path, panels, opts["--fps"], opts["--loops"]))
