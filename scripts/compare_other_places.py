"""Differences between negative and positive vectors: total energy, largest force difference and the printed property lines."""
import glob, os, re
num = r"-?\d+\.\d+(?:E[+-]\d+)?"
KEY = r"STRESS\| +[xyz] |RESP +\d|fitting points|dipole moment|acuum level|reference plane|R_LDOS|contains"
def rd(f):
    t = open(f, errors="replace").read() if os.path.exists(f) else ""
    t = t[t.rfind("PROGRAM STARTED AT"):]  # CP2K appends to an existing output
    e = re.findall(r"ENERGY\|.*?(-?\d+\.\d+)\s*\n", t)
    F = [float(x) for l in re.findall(r"FORCES\|\s+\d+\s+.*", t) for x in re.findall(num, l)[:3]]
    a = t[t.find("[ABORT]"):][:480] if "[ABORT]" in t else ""
    a = " ".join(re.sub(r"[*|\\/_]| O | {2,}", " ", a).split())
    p = [l.strip() for l in t.split("\n") if re.search(KEY, l) and "CP2K" not in l]
    for g in sorted(glob.glob(f[:-4] + "/*")):
        if re.search(r"ldos|LDOS", os.path.basename(g)) and not g.endswith(".wfn"): p += [os.path.basename(g)[-25:] + " " + l for l in open(g, errors="replace").read().split("\n") if l.strip() and not l.startswith("#")]
    return (float(e[-1]) if e else None), F, a, p
for n in sorted({os.path.basename(f)[:-4].rsplit("_pos", 1)[0] for f in glob.glob("other_after/*_pos.out")}):
    for d in ("other_before", "other_after"):
        p = rd(f"{d}/{n}_pos.out"); print(f"{n:11s} {d[6:]:6s} pos     E = {p[0]}", ("STOP " + p[2][:90]) if p[2] else "")
        for f in sorted(glob.glob(f"{d}/{n}_neg*.out")):
            q = rd(f); s = f"{n:11s} {d[6:]:6s} {f.split(n + '_')[-1][:-4]:7s}"
            if q[2] or q[0] is None: print(s, "STOP:", q[2][:170]); continue
            x = [[float(v) for l in r[3] for v in re.findall(num, l)] for r in (p, q)]
            dp = max([abs(a-b) for a, b in zip(*x)], default=0) if len(x[0]) == len(x[1]) else "other number of values"
            print(s, f"dE = {(q[0]-p[0])*27211.386:.6f} meV", f"dF = {max([abs(a-b) for a, b in zip(p[1], q[1])], default=-1):.1e}", f"largest property difference {dp} ({len(x[0])} values)")
for m in ("AlHO2", "K2PdF4"): print(m, "slab, C negative: before", rd(f"other_before/{m}_negative_c.out")[2][:130], "| after", rd(f"other_after/{m}_negative_c.out")[0], "| positive", rd(f"after/{m}_positive.out")[0])
