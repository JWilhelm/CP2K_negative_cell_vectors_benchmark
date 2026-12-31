import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({"font.family":"Liberation Sans","font.size":9,"mathtext.fontset":"custom","mathtext.it":"Liberation Sans:italic","mathtext.rm":"Liberation Sans"})
H=27.211386; rect=-177.03757871119387/2
B=[("Rectangular\ncell,\nboth versions",rect,"0.5"),("Hexagonal cell,\ncurrent CP2K\nmaster",-88.61172421821907,"#c44e52"),("Hexagonal cell,\nthis pull\nrequest",-88.51875823800525,"#4c72b0")]
fig,ax=plt.subplots(figsize=(3.7,3.0))
for i,(n,e,c) in enumerate(B):
    y=(e-rect)*H; ax.bar(i,y,.55,color=c)
    ax.text(i,y-.1 if y<-.1 else .1,("%.3f"%y).replace("-","−"),ha="center",va="top" if y<-.1 else "bottom",bbox=dict(facecolor="white",edgecolor="none",pad=1))
ax.axhline(0,color="k",lw=.8); ax.set_xticks(range(3),[b[0] for b in B]); ax.set_ylim(-3,1); ax.set_xlim(-.5,2.5)
ax.yaxis.set_major_locator(MultipleLocator(1)); ax.set_ylabel("Total energy per MoS₂ relative\nto the rectangular cell (eV)")
ax.set_title("MoS₂ monolayer, external potential 1 eV · sin(2π$y$/$L$),\n$L$: lattice period along y",fontsize=9)
ax.grid(True,color="0.85",lw=.5); ax.set_axisbelow(True); fig.tight_layout(); fig.savefig("mos2_external_potential.png",dpi=250)
