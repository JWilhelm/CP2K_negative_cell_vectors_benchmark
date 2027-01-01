"""Energy (meV) and largest force difference (hartree/bohr): python3 cmp.py <reference.out> <files>"""
import re,sys
def rd(f):
    t=open(f,errors="replace").read(); e=re.findall(r"ENERGY\|.*?(-?\d+\.\d+)\s*\n",t)
    F=[float(x) for l in re.findall(r"FORCES\|\s+\d+\s+.*",t) for x in re.findall(r"-?\d+\.\d+(?:E[+-]\d+)?",l)[:3]]
    return (float(e[-1]) if e else None),F,("ABORT" in t), "SCF run NOT" in t, len(re.findall(r"RS_GRID\|.*[Dd]istributed",t))
r=rd(sys.argv[1])
for f in sys.argv[2:]:
    q=rd(f); n=f.split("/")[-2]+"/"+f.split("/")[-1][:-4]
    if q[0] is None or r[0] is None: print(f"{n:42s} NO ENERGY",q[2]); continue
    print(f"{n:42s} E={q[0]:.10f} dE={(q[0]-r[0])*27211.386:10.6f} meV dF={max([abs(a-b) for a,b in zip(r[1],q[1])],default=-1):.1e} distributed levels {q[4]} {'NOT CONVERGED' if q[3] else ''}")
