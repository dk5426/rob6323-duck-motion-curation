"""X1 (single column): mean skill against total training steps, seeds as lines, labels on the lines. usage: fig_x1.py out.pdf"""
from fig_common import *
T=res("experiment1.json"); fig,a=plt.subplots(figsize=(3.45,1.7),layout="constrained")
for g,lab,col,lw,ly in (("A","A  feasible motions",BLUE,2.3,.42),("V","V  + infeasible variations",INK,1.7,.335),("D","D  + new infeasible families",GR,1.7,.25)):
    for s in (0,1):
        k=[v for v in sorted(map(int,T[f"x1_{g}_s{s}"])) if v<=1e8]; a.plot([v/1e6 for v in k],[T[f"x1_{g}_s{s}"][str(v)]["mean_skill"] for v in k],color=col,lw=lw if s==0 else .9,ls="-" if s==0 else (0,(3,1.5)))
    a.text(40,ly,lab,color=col,fontsize=8,va="center",fontweight="bold" if g=="A" else "normal")
a.set_xlim(0,100); a.set_xticks([0,20,40,60,80,100]); a.set_ylim(.18,.92); a.set_xlabel("total training steps (millions)"); a.set_ylabel("mean skill"); a.grid(axis="y",color="#eee",lw=.6); a.set_axisbelow(True); a.spines["bottom"].set_bounds(0,100)
save(fig,sys.argv[1])
