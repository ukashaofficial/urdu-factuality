import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, numpy as np
from matplotlib.patches import FancyBboxPatch
from pathlib import Path
D=Path(__file__).parent
plt.rcParams.update({"font.family":"DejaVu Serif","font.size":9})
def boxes(name,h,items,arrows):
    fig,ax=plt.subplots(figsize=(6.5,h)); ax.set_xlim(0,10); ax.set_ylim(0,h*1.55); ax.axis("off")
    for x,y,w,t,c in items:
        ax.add_patch(FancyBboxPatch((x,y),w,.8,boxstyle="round,pad=0.05",fc=c,ec="#333")); ax.text(x+w/2,y+.4,t,ha="center",va="center")
    for a,b,l in arrows:
        ax.annotate("",xy=b,xytext=a,arrowprops=dict(arrowstyle="->"))
        if l: ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.15,l,ha="center",fontsize=8,style="italic")
    fig.savefig(D/name,dpi=220,bbox_inches="tight"); plt.close(fig)
boxes("fig1_design.png",2.2,[(3.5,2.4,3,"English claim pair\n(Supported / Refuted)","#eee"),(0,.5,2.6,"UR\nPerso-Arabic","#dbe9f6"),(3.7,.5,2.6,"RU\npure Roman","#dbe9f6"),(7.4,.5,2.6,"RMIX\n30-50% English","#dbe9f6")],
 [((4,2.35),(1.3,1.35),""),((5,2.35),(5,1.35),""),((6,2.35),(8.7,1.35),""),((2.65,.9),(3.65,.9),"S"),((6.35,.9),(7.35,.9),"M")])
boxes("fig2_pipeline.png",1.3,[(0,.5,1.7,"Source\nsentence","#eee"),(2.05,.5,1.7,"Author\n3 forms","#eee"),(4.1,.5,1.7,"Rate and\naudit","#eee"),(6.15,.5,1.7,"Freeze and\nregister","#eee"),(8.2,.5,1.7,"Model runs\n6 per claim","#eee")],
 [((x+1.75,.9),(x+2.0,.9),"") for x in (0,2.05,4.1,6.15)])
n=np.arange(100,501,5); fig,ax=plt.subplots(figsize=(5.5,3))
for s,ls in zip((.30,.35,.40,.45),("-","--","-.",":")): ax.plot(n,280.16*s/np.sqrt(n),ls,color="k",label=f"sigma = {s:.2f}")
for x in (215,450): ax.axvline(x,color="gray",lw=.6)
ax.set_xlabel("Number of pairs"); ax.set_ylabel("Minimum detectable difference (pp)"); ax.legend(frameon=False)
fig.savefig(D/"fig3_power.png",dpi=220,bbox_inches="tight")
