"""Usage: perf_run.py <sphere|char|p2a|p2b|p2c|env> [frames=1200] [skip=400] [condition=base]
-> standalone -game CSV capture, 2560x1440 internal, High, uncapped; condition appends console commands (CONDITIONS)"""
import csv
import glob
import os
import statistics
import subprocess
import sys

ENGINE = r"C:\Program Files\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
PROJECT_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PROJECT = os.path.join(PROJECT_DIR, "ClayProto.uproject")
CSV_DIRS = (os.path.join(PROJECT_DIR, "Saved", "Profiling", "CSV"),
            os.path.join(os.environ["LOCALAPPDATA"], "UnrealEngine", "5.8", "Saved", "Profiling", "CSV"))
MAPS = {"sphere": "/Game/ClayLab/Maps/L_ClaySphereLab", "char": "/Game/ClayLab/Maps/L_CharLab",
        "p2a": "/Game/ClayLab/Maps/L_P2_A", "p2b": "/Game/ClayLab/Maps/L_P2_B", "p2c": "/Game/ClayLab/Maps/L_P2_C", "env": "/Game/ClayLab/Maps/L_EnvLab"}
WINDOW = (1920, 1080)
SCREEN_PERCENTAGE = 133.333
EXEC_CMDS = ["scalability 2", f"r.ScreenPercentage {SCREEN_PERCENTAGE}", "r.VSync 0", "t.MaxFPS 0"]
CONDITIONS = {
    "base": [],
    "gi1": ["sg.GlobalIlluminationQuality 1"],
    "gi1refl1": ["sg.GlobalIlluminationQuality 1", "sg.ReflectionQuality 1"],
    "gi3": ["sg.GlobalIlluminationQuality 3"],
    "gi3refl3": ["sg.GlobalIlluminationQuality 3", "sg.ReflectionQuality 3"],
    "megalights": ["r.MegaLights.EnableForProject 1"],
    "vsmnocache": ["r.Shadow.Virtual.Cache 0"],
    "nolanterns": ["ShowFlag.PointLights 0"],
}
COLUMNS = ("FrameTime", "GameThreadTime", "RenderThreadTime", "GPUTime")
BUDGET_MS = 1000.0 / 60.0
csv.field_size_limit(2**31 - 1)


def _csvs():
    return {f for d in CSV_DIRS for f in glob.glob(os.path.join(d, "*.csv"))}


def run(scene, frames, skip, condition="base"):
    before = _csvs()
    cmd = [ENGINE, PROJECT, MAPS[scene], "-game", "-windowed", f"-ResX={WINDOW[0]}", f"-ResY={WINDOW[1]}",
           f"-csvCaptureFrames={frames}", "-csvGpuStats", "-ExitAfterCsvProfiling", "-unattended", "-nosplash",
           "-ExecCmds=" + ",".join(EXEC_CMDS + CONDITIONS[condition]), "-stdout", "-FullStdOutLogOutput"]
    proc = subprocess.run(cmd, timeout=900, check=False, capture_output=True, text=True, errors="replace")
    new = sorted(_csvs() - before, key=os.path.getmtime)
    if not new:
        problems = [l for l in proc.stdout.splitlines() if "Error" in l or "RequestExit" in l or "Fatal" in l]
        raise RuntimeError("no CSV produced: " + " | ".join(problems[-10:]))
    return analyse(new[-1], skip)


def analyse(path, skip):
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        rows = list(csv.reader(f))
    header = rows[0]
    frame_col = header.index("FrameTime")

    def is_frame(r):
        try:
            return len(r) == len(header) and float(r[frame_col]) >= 0
        except ValueError:
            return False

    data = [r[:len(header)] for r in rows[1:] if is_frame(r[:len(header)])][skip:]
    out = {"csv": path, "frames": len(data)}
    for name in COLUMNS + tuple(h for h in header if h.startswith("GPU/") and h not in COLUMNS):
        if name not in header:
            continue
        values = sorted(float(r[header.index(name)]) for r in data)
        if not values:
            continue
        out[name] = (statistics.median(values), values[int(len(values) * 0.95) - 1])
    return out


def report(scene, result, condition="base"):
    print(f"== {scene} [{condition}]  frames={result['frames']}  ({os.path.basename(result['csv'])})")
    for name in COLUMNS:
        if name in result:
            med, p95 = result[name]
            print(f"  {name:18s} median {med:6.2f} ms  p95 {p95:6.2f} ms")
    gpu = sorted(((k, v) for k, v in result.items() if k.startswith("GPU/")), key=lambda kv: -kv[1][0])
    for name, (med, p95) in gpu[:16]:
        print(f"  {name:38s} median {med:6.3f} ms")
    frame = result.get("FrameTime", (0, 0))[0]
    print(f"  budget {BUDGET_MS:.1f} ms -> {'OK' if frame and frame <= BUDGET_MS else 'OVER'} (median frame {frame:.2f} ms)")


if __name__ == "__main__":
    scene = sys.argv[1]
    frames = int(sys.argv[2]) if len(sys.argv) > 2 else 1200
    skip = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    condition = sys.argv[4] if len(sys.argv) > 4 else "base"
    report(scene, run(scene, frames, skip, condition), condition)
