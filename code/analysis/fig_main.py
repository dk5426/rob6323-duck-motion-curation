"""Phase 1, main figure (full width): (a) training until 90% of motions are learned, every seed a dot; (b) learning after the selection. usage: fig_main.py out.pdf 1,2,3"""
from fig_common import *
O=res("experiment2.json")["seeds"]; S=[s for s in sys.argv[2].split(",") if s in O]
fig,(a,b)=plt.subplots(1,2,figsize=(7.16,2.3),layout="constrained",gridspec_kw=dict(width_ratios=[1,1.12]))
R=[("perfect","Oracle",GR),("within_policy","Type-normalised (ours)",BLUE),("within_zero","Open-loop",GR),("within_policy_50","Type-normalised, keep half",GR),("everything","Full library",INK),("random","Random",GR),("raw_policy","Raw error",GR)]
n=len(R)
for i,(arm,lab,col) in enumerate(R):
    y=n-1-i; v=[(O[s][arm]["steps09"],O[s][arm]["last"]) for s in S if arm in O[s] and len(O[s][arm]["cov"])>=9]; ok=[x for x,_ in v if x]
    for j,x in enumerate(ok): a.plot(x,y+(j-(len(ok)-1)/2)*.13,"o",ms=5,mfc=col,mec="white",mew=.5,zorder=3)
    if ok and len(ok)==len(v): a.plot([np.mean(ok)]*2,[y-.33,y+.33],color=col,lw=1.2,zorder=2); a.text(max(ok)+2.6,y,f"{np.mean(ok):.0f}M",va="center",fontsize=8.5,color=col,fontweight="bold" if arm=="within_policy" else "normal")
    else:
        k=len(v)-len(ok); a.annotate("",xy=(END+6,y),xytext=(END-.5,y),arrowprops=dict(arrowstyle="-|>",color=col,lw=1.2),zorder=3)
        a.text(END+7,y,"never reached" if k==len(v) else f"{k} of {len(v)} runs never",va="center",fontsize=8,color=col)
a.axvspan(END,114,color="#f3f3f3",zorder=0); a.axvline(14.41792,color=LG,lw=.8,zorder=0); a.text(15,n-.62,"motions selected",fontsize=7.5,color="#777")
a.text(END+1,n-.62,"training ended",fontsize=7.5,color="#777")
a.set_yticks(range(n)); a.set_yticklabels([r[1] for r in R][::-1])
for t,(arm,lab,col) in zip(a.get_yticklabels(),R[::-1]): t.set_color(col if arm in("within_policy","everything") else "#444"); t.set_fontweight("bold" if arm=="within_policy" else "normal")
a.set_xlim(12,114); a.set_xticks([20,30,40,50,60]); a.set_ylim(-.65,n-.25); a.set_xlabel("training steps (millions)"); a.set_title("(a) Steps to learn 90% of motions"); a.grid(axis="x",color="#eee",lw=.6); a.set_axisbelow(True); a.tick_params(axis="y",length=0)
L=[("perfect","Oracle",GR,(0,(4,2)),1.5,101.5),("within_policy","Type-normalised (ours)",BLUE,"-",2.6,96.2),("everything","Full library",INK,"-",1.9,90.5),("random","Random",GR,"-",1.4,83.5),("raw_policy","Raw error",GR,"-",1.4,66.5)]
for arm,lab,col,ls,lw,ly in L:
    ss=[s for s in S if arm in O[s]]; k=sorted(set.intersection(*[set(map(int,O[s][arm]["cov"])) for s in ss])-{14417920}); st=[O[s]["everything"]["cov"]["14417920"] for s in ss]
    X=np.r_[14.41792,np.array(k)/1e6]; Y=np.c_[st,[[O[s][arm]["cov"][str(v)] for v in k] for s in ss]]*100
    for y in Y: b.plot(X,y,color=col,ls=ls,lw=.6,alpha=.4)
    b.plot(X,Y.mean(0),color=col,ls=ls,lw=lw); ym=Y.mean(0)[-1]; b.plot([END+.4,66.3,66.9],[ym,ly,ly],color=col,lw=.7,alpha=.8,clip_on=False)
    b.text(67.5,ly,lab,color=col,fontsize=8.3,va="center",fontweight="bold" if arm=="within_policy" else "normal")
b.axhline(90,color=LG,lw=.8,zorder=0); b.axvline(14.41792,color=LG,lw=.8,zorder=0); b.annotate("motions selected here;\ntraining goes on with them",xy=(14.8,33),xytext=(34,38),fontsize=8,color="#777",va="center",linespacing=1.15,arrowprops=dict(arrowstyle="-",color="#aaa",lw=.8))
b.set_xlim(13.5,99); b.set_ylim(30,105); b.set_xticks([20,30,40,50,60]); b.set_yticks([40,60,80,90,100]); b.set_xlabel("training steps (millions)"); b.set_ylabel("motions learned (%)"); b.set_title("(b) Progress after the selection"); b.grid(axis="y",color="#eee",lw=.6); b.set_axisbelow(True); b.spines["bottom"].set_bounds(13.5,65)
save(fig,sys.argv[1])
