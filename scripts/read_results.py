#!/usr/bin/env python3
"""Reads all outputs and writes results.csv and table.md."""
import csv, glob, os, re

HARTREE_IN_EV = 27.211386245988
def last(pattern, text):
    m = re.findall(pattern, text)
    return m[-1] if m else None

rows = []
for name in ("AlHO2", "K2PdF4", "Fe2SeTe", "BaI2O", "Au2O8Sr", "CuGeO3", "AuKS"):
    r = {"material": name}
    for build in ("before", "after"):
        for sign in ("negative", "positive"):
            t = open(f"outputs/{build}/{name}_{sign}.out", errors="replace").read()
            key = f"{build}_{sign}"
            n = [int(x) for x in re.findall(r"Number of electrons: +(\d+)", t)]
            r["electrons"] = sum(n[:2]) if "Spin 2" in t else n[0]
            r[key + "_energy_Ha"] = float(last(r"ENERGY\| Total FORCE_EVAL .*?(-?\d+\.\d+)\s*\n", t))
            r[key + "_charge"] = float(last(r"Total charge density on r-space grids: +(-?\d+\.\d+)", t))
            r[key + "_scf_steps"] = int(last(r"SCF run converged in +(\d+) steps", t) or -1)
            r[key + "_time_s"] = float(last(r"\n CP2K +1 .* (\d+\.\d+)\n", t))
    rows.append(r)
with open("results.csv", "w", newline="") as f:
    w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)
with open("table.md", "w") as f:
    f.write("| material | negative vectors, current CP2K master: E (Ha) / total charge / SCF steps | negative vectors, with the change: E (Ha) / total charge / SCF steps "
            "| positive vectors, current CP2K master: E (Ha) / SCF steps | positive vectors, with the change: E (Ha) | E(negative) - E(positive), with the change (meV) |\n|---|---|---|---|---|---|\n")
    for r in rows:
        d = (r["after_negative_energy_Ha"] - r["after_positive_energy_Ha"])*HARTREE_IN_EV*1000
        f.write(f"| {r['material']} | {r['before_negative_energy_Ha']:.9f} / {r['before_negative_charge']:.6f} / {r['before_negative_scf_steps']} "
                f"| {r['after_negative_energy_Ha']:.9f} / {abs(r['after_negative_charge']):.6f} / {r['after_negative_scf_steps']} "
                f"| {r['before_positive_energy_Ha']:.9f} / {r['before_positive_scf_steps']} | {r['after_positive_energy_Ha']:.9f} | {d:.6f} |\n")
print(open("table.md").read())

print("| material | GPU, current CP2K master, negative vectors | GPU, with the change, negative vectors: E (Ha) | GPU, with the change, positive vectors: E (Ha) | difference (meV) |\n|---|---|---|---|---|")
for r in rows:
    n = r["material"]; e = []
    for sign in ("negative", "positive"):
        e.append(float(last(r"ENERGY\| Total FORCE_EVAL .*?(-?\d+\.\d+)\s*\n", open(f"outputs/gpu_after/{n}_{sign}.out", errors="replace").read())))
    b = open(f"outputs/gpu_before/{n}_negative.out", errors="replace").read() + open(f"outputs/gpu_before/{n}_negative.err", errors="replace").read()
    stop = last(r"cudaError\w+|entropic energy is NaN or Inf", b)
    print(f"| {n} | stops: {stop} | {e[0]:.9f} | {e[1]:.9f} | {(e[0] - e[1])*HARTREE_IN_EV*1000:.6f} |")
