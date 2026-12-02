"""Ratio study, three seeds: steps to learn 90% of motions and final skill against the share of infeasible motions. usage: fig_ratio3.py out.pdf"""
from fig_common import *
O=res("ratio_study.json"); N=["84","162","324","632"]; xs=np.arange(4); S=["1","2","3"]
R=[("perfect","Oracle",GR,(0,(4,2)),1.4),("within_policy","Type-normalised (ours)",BLUE,"-",2.5),("within_zero","Open-loop",GR,"-",1.2),("everything","Full library",INK,"-",1.9),("raw_policy","Raw error",GR,(0,(1,1.6)),1.7)]
TOP={"everything":70,"raw_policy":74}; JIT={"perfect":-.12,"within_policy":0,"within_zero":.12,"everything":-.06,"raw_policy":.06}
fig,(a,b)=plt.subplots(1,2,figsize=(7.16,2.9),layout="constrained")
for arm,lab,col,ls,lw in R:
    z=4 if arm=="within_policy" else 2; mean=[]
    for x,n in zip(xs,N):
        v=[O[n][s][arm]["steps09"] for s in S]
        for k,y in enumerate(v):
            if y: a.plot(x+JIT[arm],y,"o",ms=3.2,color=col,alpha=.55,mec="none",zorder=z)
            else: a.plot(x+JIT[arm]+(k-1)*.07,TOP[arm],"^",ms=4.5,color=col,alpha=.85,mec="none",zorder=z)
        mean.append(np.mean(v) if all(v) else None)
    pts=[(x,y) for x,y in zip(xs,mean) if y is not None]; a.plot(*zip(*pts),color=col,ls=ls,lw=lw,zorder=z)
    if len(pts)<4: a.plot([pts[-1][0],pts[-1][0]+1],[pts[-1][1],TOP[arm]],color=col,ls=(0,(1,1.6)),lw=1,zorder=1)
    sk=[np.mean([O[n][s][arm]["skill"] for s in S]) for n in N]; b.plot(xs,sk,color=col,ls=ls,lw=lw,zorder=z)
    for x,n in zip(xs,N):
        for s in S: b.plot(x+JIT[arm],O[n][s][arm]["skill"],"o",ms=3.2,color=col,alpha=.55,mec="none",zorder=z)
bold=lambda arm: "bold" if arm=="within_policy" else "normal"
for arm,lab,col,y in (("perfect","Oracle",GR,31.3),("within_policy","Type-normalised (ours)",BLUE,37.6),("within_zero","Open-loop",GR,42.0)): a.text(3.22,y,lab,color=col,fontsize=8.2,va="center",fontweight=bold(arm))
a.text(3.22,TOP["everything"],"Full library",color=INK,fontsize=8.2,va="center"); a.text(3.22,TOP["raw_policy"],"Raw error",color=GR,fontsize=8.2,va="center")
a.axhspan(64.88,77,color="#f3f3f3",zorder=0); a.text(-.25,76,"not reached within 64.9M steps",fontsize=7.6,color="#777",va="center")
a.set_ylim(27,77.5); a.set_yticks([30,40,50,60]); a.set_ylabel("training steps (millions)"); a.set_title("(a) Steps until 90% of motions are learned"); a.set_xlim(-.35,5.0)
lab={"perfect":.818,"within_policy":.797,"within_zero":.773,"everything":.687,"raw_policy":.574}
for arm,l,col,ls,lw in R: b.text(3.22,lab[arm],l,color=col,fontsize=8.2,va="center",fontweight=bold(arm))
b.set_ylim(.54,.84); b.set_title("(b) Mean skill after 64.9M steps"); b.set_ylabel("mean skill"); b.set_xlim(-.35,5.0)
for z in (a,b): z.set_xticks(xs); z.set_xticklabels(["84","162","324","632"]); z.set_xlabel("infeasible motions added to the 84 feasible ones"); z.grid(axis="y",color="#eee",lw=.6); z.set_axisbelow(True); z.spines["bottom"].set_bounds(-.35,3.2)
save(fig,sys.argv[1])
