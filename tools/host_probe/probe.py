"""Single-thread synthetic host comparison. No raw process lists or hostnames."""
import json
import os
import platform
import statistics as st
import subprocess
import sys
import time
from pathlib import Path

import psutil

TASKS = ("old_simd", "new_simd", "old_scalar", "new_scalar", "math", "memory")
CYCLES = 24


def schedule(i):
    products = list(TASKS[:4])
    offset = i % 4
    products = products[offset:] + products[:offset]
    if (i // 4) % 2:
        products.reverse()
    controls = TASKS[4:] if (i // 2) % 2 else TASKS[4:][::-1]
    order = [controls[0], *products[:2], controls[1], *products[2:]]
    return [task for task in order for _ in range(2)]


def ranks(xs):
    ordered = sorted(xs)
    return [ordered.index(x) + (ordered.count(x)-1)/2 for x in xs]


def rho(x, y):
    if min(len(set(x)), len(set(y))) < 2:
        return None
    return st.correlation(ranks(x), ranks(y))


def noisy(deltas):
    return st.median(deltas) > 1 or sum(d > 3 for d in deltas) >= 6


def summarize(rows):
    expected = [(i, task) for i in range(CYCLES) for task in schedule(i)]
    if [(r["cycle"], r["task"]) for r in rows] != expected:
        raise ValueError("wrong task order or incomplete run")
    result, series = {}, {}
    for name in TASKS:
        subset = [r for r in rows if r["task"] == name]
        wall = [r["wall_ms"] for r in subset]
        cpu = [r["cpu_ms"] for r in subset]
        other = [r["other_cores"] for r in subset]
        delta = [200*abs(a-b)/(a+b) for a,b in zip(wall[::2],wall[1::2])]
        avg = [st.mean(wall[i:i+2]) for i in range(0,len(wall),2)]
        load = [st.mean(other[i:i+2]) for i in range(0,len(other),2)]
        series[name] = avg
        order = sorted(range(CYCLES), key=avg.__getitem__)
        diff = st.mean(load[i] for i in order[-6:])-st.mean(load[i] for i in order[:6])
        result[name] = dict(median_ms=st.median(wall), median_cpu_ms=st.median(cpu),
                            median_abs_pct=st.median(delta), over3=sum(d>3 for d in delta),
                            noisy=noisy(delta), rho_load=rho(avg,load), busy_difference=diff)
    for name in TASKS:
        result[name]["rho_new_simd"] = rho(series["new_simd"],series[name])
    return result


def worker_cpu(proc):
    t = proc.cpu_times()
    return t.user + t.system


def sample(workers, task):
    who, _, mode = task.partition("_")
    child, proc = workers[who if mode else "control"]
    psutil.cpu_percent()
    before = worker_cpu(proc)
    start = time.perf_counter_ns()
    child.stdin.write((mode or task)+"\n")
    child.stdin.flush()
    result = child.stdout.readline().strip()
    seconds = (time.perf_counter_ns()-start)*1e-9
    used = worker_cpu(proc)-before
    busy = psutil.cpu_percent()
    if not result.isdigit() or seconds <= 0:
        raise RuntimeError(f"worker failed for {task}")
    return dict(task=task, wall_ms=seconds*1000, cpu_ms=used*1000, busy_pct=busy,
                other_cores=max(0, psutil.cpu_count()*busy/100-used/seconds),
                checksum=result)


def run(out, smoke=False):
    out.mkdir(exist_ok=False)
    idle = [psutil.cpu_percent(interval=1) for _ in range(5)]
    meta = dict(system=platform.system(), release=platform.release(), arch=platform.machine(),
                image=os.getenv("ImageVersion"), pre_busy_pct=idle, cpus=psutil.cpu_count(),
                ram_bytes=psutil.virtual_memory().total, psutil=psutil.__version__)
    (out/"host.json").write_text(json.dumps(meta,indent=2))
    workers, rows, checks = {}, [], {}
    try:
        for who in ("old","new","control"):
            exe = Path(who+(".exe" if os.name=="nt" else "")).resolve()
            child = subprocess.Popen([str(exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     text=True, bufsize=1)
            workers[who] = child, psutil.Process(child.pid)
        for name in TASKS:
            sample(workers,name)
        with (out/"rows.jsonl").open("w") as f:
            for i in range(2 if smoke else CYCLES):
                between = psutil.cpu_percent(interval=1)
                for name in schedule(i):
                    row = sample(workers,name)
                    backend = name.partition("_")[2]
                    if backend and checks.setdefault(backend,row["checksum"]) != row["checksum"]:
                        raise RuntimeError("output checksum mismatch")
                    row.update(cycle=i, before_cycle_busy_pct=between)
                    rows.append(row)
                    print(json.dumps(row), file=f, flush=True)
                print("cycle",i+1,flush=True)
    finally:
        for child, _ in workers.values():
            child.stdin.close()
            child.wait(timeout=10)
    if not smoke:
        (out/"summary.json").write_text(json.dumps(summarize(rows),indent=2))


if __name__ == "__main__":
    if os.environ.get("RAYON_NUM_THREADS") != "1":
        raise ValueError("expected one Rayon thread")
    run(Path(sys.argv[1]), "--smoke" in sys.argv[2:])
