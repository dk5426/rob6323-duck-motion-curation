"""Phase 1, which motions gain (single column). usage: fig_types.py out.pdf 1,2,3"""
from fig_common import *
O=res("experiment2.json")["seeds"]; S=[s for s in sys.argv[2].split(",") if s in O]; types=sorted({t for s in S for t in O[s]["perfect"]["by_type"]["64880640"]})
m=lambda arm,t: np.mean([O[s][arm]["by_type"]["64880640"][t] for s in S if arm in O[s]]); d=sorted(types,key=lambda t: m("within_policy",t)-m("everything",t))
fig,c=plt.subplots(figsize=(3.45,2.45)); fig.subplots_adjust(left=.3,right=.97,bottom=.2,top=.9)
for y,t in enumerate(d):
    e,o,r=m("everything",t),m("within_policy",t),m("raw_policy",t); c.plot([e,o],[y,y],color=BLUE if o>=e else "#c9720b",lw=2.2,alpha=.45,zorder=1,solid_capstyle="round")
    c.plot(r,y,"x",ms=4.6,color=GR,mew=1.2,zorder=2); c.plot(e,y,"o",ms=5.4,mfc="white",mec=INK,mew=1.3,zorder=3); c.plot(o,y,"o",ms=5.6,color=BLUE,zorder=4)
c.set_yticks(range(len(d))); c.set_yticklabels([nice.get(t,t.replace("_"," ").capitalize()) for t in d]); c.set_xlim(0,1.0); c.set_ylim(-.7,len(d)-.3); c.set_xlabel("skill at 64.9 million steps\n(0: standing still, 1: perfect tracking)"); c.grid(axis="x",color="#eee",lw=.6); c.set_axisbelow(True); c.tick_params(axis="y",length=0)
for i,(mk,kw,lab) in enumerate((("o",dict(color=BLUE,ms=5.6),"ours"),("o",dict(mfc="white",mec=INK,mew=1.3,ms=5.4),"full library"),("x",dict(color=GR,mew=1.2,ms=4.6),"raw error"))): c.plot([],[],mk,label=lab,**kw)
c.legend(loc="lower center",bbox_to_anchor=(.42,1.0),ncol=3,frameon=False,fontsize=8.5,handletextpad=.1,columnspacing=.9); c.spines["left"].set_visible(False)
save(fig,sys.argv[1])
