import json,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'; O=R+'scale_a/figs/'
BL,OR,GR,RD,SK='#0072B2','#E69F00','#009E73','#D55E00','#56B4E9'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def load(n): return json.load(open(R+'overnight/recall/runs/%s/raw_%s.json'%(n,n)))
t0=27020.0; W=(-5,320)
fig,ax=plt.subplots(1,2,figsize=(6.6,3.9),dpi=150,sharey=True)
for a,(n,ttl) in zip(ax,(('G300W_f2_ON27G','GABA on (f2)'),('G300W_f2x_ON27G','GABA off (f2x)'))):
    d=load(n); ev=[e for e in d['events'] if e['t']==t0][0]
    cue=set(ev['cue']) if isinstance(ev['cue'],list) else set(); mem=set(d['members']); ints=set(d['ints'])
    ids=sorted(int(k) for k in d['spikes']); 
    order={i:j for j,i in enumerate(sorted(i for i in ids if i in ints)+sorted(i for i in ids if i not in ints and i not in mem)+sorted(i for i in ids if i in mem))}
    for k,v in d['spikes'].items():
        i=int(k); x=[s-t0 for s in v if W[0]<=s-t0<=W[1]]
        if not x: continue
        c=RD if i in ints else (GR if i in mem else '#888')
        a.scatter(x,[order[i]]*len(x),s=2,c=c,lw=0)
    a.set_title(ttl,fontsize=10); a.set_xlabel('ms from cue onset'); a.set_xlim(*W)
ax[0].set_ylabel('cell (interneurons, other pyr, memory)')
ax[0].scatter([],[],c=RD,s=8,label='interneuron'); ax[0].scatter([],[],c=GR,s=8,label='memory member'); ax[0].scatter([],[],c='#888',s=8,label='other pyramidal'); ax[0].legend(fontsize=7,frameon=False,loc='upper right')
fig.suptitle('G300W_D013, same 75% cue (event at 27,020 ms): inhibition stops recall',fontsize=10)
fig.text(0.01,0.01,'Measured (confirm key ON27G, f2 / f2x). Under Q1-Q5.',fontsize=7.5,color='#444')
fig.tight_layout(rect=(0,.04,1,.95)); fig.savefig(O+'fig5_raster_f2_vs_f2x.png'); plt.close(fig)
# table image
rows=['1 arbors: len 21-59k um, reach >= 380','2 Pyr->Pyr p','3 recall (75/50 %, blank, single, unrelated)','3 weak 25 % cue: zero recruiting events','4 stops by inhibition (GABA off fails)','5 caps (49.5 cell, 6.86 pair combined)']
cols=['V2T140\nattempt 1','V2T140\nattempt 2','G300W\nf1 (T 41)','G300W\nf2 (T 31)']
P,F,N='pass','FAIL','pass*'
M=[[P,P,P,P],['fallback','fallback','full','full'],[P,P,P,P],[P,P,'FAIL 2/6','FAIL 1/6'],[P,P,P,P],['24 pairs >6.86\ncombined',P,P,P]]
fig,a=plt.subplots(figsize=(6.6,3.9),dpi=150); a.axis('off')
t=a.table(cellText=M,rowLabels=rows,colLabels=cols,loc='center',cellLoc='center'); t.auto_set_font_size(False); t.set_fontsize(7.5); t.scale(1,2.3)
for (r,c),cell in t.get_celld().items():
    if r>0 and c>=0:
        s=M[r-1][c]
        cell.set_facecolor('#c8e6c9' if s==P else ('#ffcdd2' if ('FAIL' in s or '>6.86' in s) else '#e3f2fd'))
fig.suptitle('Goal items 1-5 by confirm attempt (ball <= 2 stretch missed in all)',fontsize=10,x=0.5)
fig.text(0.01,0.01,'Measured (check/SCORECARD_overnight.md), under Q1-Q5.\nHit: V2T140 attempt 2 (fallback band). G300W misses only the strict 25 % rule.',fontsize=7,color='#444')
fig.tight_layout(rect=(0,.07,1,.95)); fig.savefig(O+'fig6_goal_table.png'); plt.close(fig)
