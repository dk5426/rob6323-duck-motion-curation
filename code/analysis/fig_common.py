import json, os, sys, numpy as np, matplotlib; matplotlib.use("pdf"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"Arial","font.size":8.3,"axes.titlesize":8.8,"axes.titleweight":"bold","axes.labelsize":8.3,"xtick.labelsize":7.8,"ytick.labelsize":7.8,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42,"axes.linewidth":.7,"axes.edgecolor":"#777","xtick.color":"#444","ytick.color":"#444","axes.titlelocation":"left","axes.titlepad":7})
BLUE="#1f6fd6"; INK="#222"; GR="#7d7d7d"; LG="#c4c4c4"; END=64.88064
W=("side_step","turn_in_place","walk_back","walk_fwd","walk_turn")
nice={"walk_fwd":"Walk forward","walk_back":"Walk back","walk_turn":"Walk and turn","side_step":"Side step","turn_in_place":"Turn in place","leg_lift":"Leg lift"}
def save(fig,path): fig.savefig(path); fig.savefig(path.replace(".pdf",".png"),dpi=300)

RES=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","..","results")
res=lambda name: json.load(open(os.path.join(RES,name)))
