#!/usr/bin/env python3
"""Supercells of the K2PdF4 monolayer for the scaling test: 2x2 (1, 4, 16 cores) and 5x5 (1 and 4 nodes)."""
import re
for n, k, steps in ((2, 3, 20), (5, 1, 12)):
    for sign in ("negative", "positive"):
        s = open(f"inputs/K2PdF4_{sign}.inp").read()
        a = float(re.search(r"\n +A (\S+)", s)[1]); b = float(re.search(r"\n +B \S+ (\S+)", s)[1])
        coord = re.search(r"&COORD\n(.*?)\n +&END COORD", s, re.S)[1].split("\n")
        new = []
        for i in range(n):
            for j in range(n):
                for line in coord:
                    e, x, y, z = line.split()
                    new.append(f"      {e} {float(x) + i*a:.8f} {float(y) + j*b:.8f} {z}")
        s = s.replace("\n".join(coord), "\n".join(new))
        s = s.replace(f"A {a:.8f}", f"A {n*a:.8f}").replace(f"B 0.0 {b:.8f}", f"B 0.0 {n*b:.8f}")
        s = re.sub(r"MONKHORST-PACK .*", f"MONKHORST-PACK {k} {k} 1", s).replace("CUTOFF 600", "CUTOFF 1000")
        s = s.replace("MAX_SCF 60", f"IGNORE_CONVERGENCE_FAILURE T\n      MAX_SCF {steps}").replace("EPS_SCF 1.0E-7", "EPS_SCF 1.0E-12")
        s = re.sub(r"PROJECT .*", f"PROJECT K2PdF4_{n}x{n}_{sign}", s)
        open(f"scaling/K2PdF4_{n}x{n}_{sign}.inp", "w").write(s)
