import re,numpy as np,matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"Liberation Sans","font.size":9})
last=lambda f: float([x for x in open(f,errors="replace") if x.startswith(" CP2K  ")][-1].split()[-1])
M=["AlHO2","K2PdF4","Fe2SeTe","BaI2O","Au2O8Sr","CuGeO3","AuKS"]; w=0.36
fig,ax=plt.subplots(figsize=(5,2.9))
for k,(t,lab,c) in enumerate([("cudabase","Before: grid routines on 4 CPU cores","0.6"),("cuda","This pull request: grid routines on a GPU (Nvidia A40)","tab:orange")]):
    y=[np.mean([last(f"gpuab_{t}_{r}/{m}_negative.out") for r in (1,2)]) for m in M]; print(t,np.round(y,1),round(sum(y),1)); ax.bar(np.arange(7)+(k-0.5)*w,y,w,color=c,edgecolor="black",linewidth=0.5,label=lab)
ax.set_xticks(range(7),[re.sub(r"(\d)",r"$_\1$",m) for m in M]); ax.set_ylabel("Run time of CP2K (s)"); ax.set_title("Monolayers with A, B along −x, −y",fontsize=9)
ax.set_ylim(0,30); ax.yaxis.set_major_locator(plt.MultipleLocator(5)); ax.grid(True,color="0.85",linewidth=0.5); ax.set_axisbelow(True)
ax.legend(loc="upper left",frameon=True,fancybox=False,edgecolor="black",facecolor="white",framealpha=1,fontsize=8); fig.tight_layout(); fig.savefig("run_time.png",dpi=200)
