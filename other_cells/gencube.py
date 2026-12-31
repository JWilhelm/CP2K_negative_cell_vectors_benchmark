# pot.cube with V = 1 eV sin(2 pi x/L) on the grid of the cell of each extcube input; grid size from the extpot run
import math,re,glob
H=8.0/0.529177210903
t=open('out_v2/extpot_ref/out',errors='replace').read()
C={'ref':((1,0,0),(0,1,0),(0,0,1)),'skew':((1,0,0),(1,1,0),(0,0,1)),'perm':((0,1,0),(1,0,0),(0,0,1)),'tilt':((1,0,0),(0,1,0),(1,0,1)),'negc':((1,0,0),(0,1,0),(0,0,-1))}
for k,c in C.items():
    t=open(f'out_v2/extpot_{"ref" if k=="negc" else k}/out',errors='replace').read()
    n=[int(m) for m in re.findall(r"PW_GRID\|\s+Bounds\s+\d\s+-?\d+\s+-?\d+\s+Points:\s+(\d+)",t)[:3]]; print(k,n)
    s="V\nx y z\n    0 0.0 0.0 0.0\n"+"".join(f"{n[i]:5d} "+" ".join(f"{c[i][j]*H/n[i]:.8f}" for j in range(3))+"\n" for i in range(3))
    o=[s]
    for i in range(n[0]):
        for j in range(n[1]):
            l=[f"{math.sin(2*math.pi*(c[0][0]*i/n[0]+c[1][0]*j/n[1]+c[2][0]*m/n[2]))/27.211386:13.5E}" for m in range(n[2])]
            o.append("\n".join("".join(l[q:q+6]) for q in range(0,n[2],6))+"\n")
    for r in ('','_1rank'): open(f'geo/extcube_{k}{r}.cube','w').write("".join(o))
