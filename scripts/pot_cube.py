"""pot.cube with V = 1 eV sin(2 pi x/L) for the extcube inputs; usage: pot_cube.py <output with the grid size> <+1 or -1: direction of A> <folder>"""
import math, re, sys
t = open(sys.argv[1], errors="replace").read(); s = int(sys.argv[2])
n = [int(m.split()[-1]) for m in re.findall(r"PW_GRID\|\s+Bounds\s+\d\s+-?\d+\s+-?\d+\s+Points:\s+\d+", t)[:3]]
h = 8.0/0.529177210903; f = open(sys.argv[3] + "/pot.cube", "w")
f.write("V\nx y z\n    0 0.0 0.0 0.0\n"); [f.write(f"{n[i]:5d} " + " ".join(f"{(s if i == 0 else 1)*h/n[i] if i == j else 0.0:.8f}" for j in range(3)) + "\n") for i in range(3)]
for i in range(n[0]):
    v = f"{s*math.sin(2*math.pi*i/n[0])/27.211386:13.5E}"
    for j in range(n[1]):
        l = [v]*n[2]; f.write("\n".join("".join(l[k:k+6]) for k in range(0, n[2], 6)) + "\n")
