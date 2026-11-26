"""Usage: stepstats.py log.csv [...] -> pose step intervals (ms) and pose/boil step frame alignment"""
import csv
import statistics
import sys


def analyse(path, eps=0.01):
    rows = [tuple(map(float, r)) for r in list(csv.reader(open(path)))[1:]]
    pose = [i for i in range(1, len(rows)) if max(abs(rows[i][k] - rows[i - 1][k]) for k in (2, 3, 4)) > eps]
    boil = [i for i in range(1, len(rows)) if len(rows[i]) > 5 and rows[i][5] != rows[i - 1][5]]
    steps = [(rows[b][0] - rows[a][0]) * 1000 for a, b in zip(pose, pose[1:])]
    frame_ms = statistics.median(r[1] for r in rows) * 1000
    shared = len(set(pose) & set(boil))
    moved = sum(1 for a, b in zip(rows, rows[1:]) if len(b) > 6 and b[6] != a[6])
    return len(rows), frame_ms, sorted(steps), pose, boil, shared, moved


for path in sys.argv[1:]:
    n, frame_ms, q, pose, boil, shared, moved = analyse(path)
    line = (f"{path.replace(chr(92), '/').split('/')[-1]:16s} frames={n:4d} frame={frame_ms:5.1f}ms pose_steps={len(pose):3d} "
            f"step_ms median={statistics.median(q):6.1f} p10={q[len(q) // 10]:6.1f} p90={q[9 * len(q) // 10]:6.1f}")
    if boil:
        line += f" | boil_steps={len(boil):3d} same_frame={shared}/{min(len(pose), len(boil))}"
    if moved:
        line += f" | actor_moved_frames={moved}/{n - 1}"
    print(line)
