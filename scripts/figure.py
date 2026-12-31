#!/usr/bin/env python3
"""Figure of the pull request: total energy and total charge of the seven materials."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 9, "mathtext.fontset": "custom", "mathtext.it": "Liberation Sans:italic", "mathtext.rm": "Liberation Sans"})
LABEL = {"AlHO2": "AlHO$_2$", "K2PdF4": "K$_2$PdF$_4$", "Fe2SeTe": "Fe$_2$SeTe", "BaI2O": "BaI$_2$O", "Au2O8Sr": "Au$_2$O$_8$Sr", "CuGeO3": "CuGeO$_3$", "AuKS": "AuKS"}
HARTREE_IN_KEV = 0.027211386245988
rows = list(csv.DictReader(open("results.csv")))
x = range(len(rows))
series = [("before_negative", "A or B along a negative axis, current CP2K master", "#c0392b", -0.27),
          ("after_negative", "A or B along a negative axis, this pull request", "#2471a3", 0.0),
          ("before_positive", "Same lattice, A and B along +x and +y, current CP2K master", "0.55", 0.27)]
fig, axes = plt.subplots(2, 1, figsize=(5.6, 5.4), sharex=True)
for key, label, colour, shift in series:
    axes[0].bar([i + shift for i in x], [float(r[key + "_energy_Ha"])*HARTREE_IN_KEV for r in rows], 0.25, color=colour, label=label)
    axes[1].bar([i + shift for i in x], [abs(float(r[key + "_charge"])) for r in rows], 0.25, color=colour, label=label)
axes[0].set_ylabel("Total energy (keV)"); axes[1].set_ylabel("Total charge of the cell (e)")
axes[0].set_ylim(-10, 50); axes[1].set_ylim(0, 100)
axes[0].yaxis.set_major_locator(MultipleLocator(10)); axes[1].yaxis.set_major_locator(MultipleLocator(20))
axes[0].yaxis.set_minor_locator(MultipleLocator(5)); axes[1].yaxis.set_minor_locator(MultipleLocator(10))
axes[0].axhline(0, color="black", linewidth=0.8)
for ax, text in zip(axes, ("(a)", "(b)")):
    ax.grid(True, color="0.85", linewidth=0.5); ax.grid(True, which="minor", color="0.93", linewidth=0.4); ax.set_axisbelow(True)
    ax.text(0.015, 0.95, text, transform=ax.transAxes, va="top", bbox=dict(facecolor="white", edgecolor="none", pad=1))
axes[0].legend(loc="upper right", frameon=True, fancybox=False, edgecolor="black", facecolor="white", framealpha=1)
axes[1].text(0.985, 0.95, "Blue and grey: 0 for all materials", transform=axes[1].transAxes, va="top", ha="right", bbox=dict(facecolor="white", edgecolor="none", pad=1))
axes[1].set_xticks(list(x), [LABEL[r["material"]] for r in rows])
fig.tight_layout(); fig.savefig("energy_and_charge.png", dpi=250)
