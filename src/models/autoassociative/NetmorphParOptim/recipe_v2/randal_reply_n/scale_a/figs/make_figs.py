import json,glob,numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
O=R+'scale_a/figs/'
BL,OR,GR,RD,SK='#0072B2','#E69F00','#009E73','#D55E00','#56B4E9'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
def fig(): return plt.subplots(figsize=(6,3.733),dpi=150)
def cap(f,t): f.text(0.01,0.01,t,fontsize=7.5,color='#444',ha='left',va='bottom',wrap=True)
# fig1
s=json.load(open(R+'days_b/scores.json'))
L=[s[k]['metrics']['length.axon.interneuron']['mean'] for k in s]; X=[s[k]['metrics']['reach_max.axon.interneuron']['mean'] for k in s]
f,a=fig(); a.axvspan(21000,59000,color=SK,alpha=.3,label='natural axon length target 21,000-59,000 um')
a.axhline(390,ls='--',color='k',lw=1,label='reach 390 um')
a.scatter(L,X,c=BL,s=22,label='23 finished growths')
for k,c in (('s0024',RD),('s0029',RD),('s0009',GR)):
    l=s[k]['metrics']['length.axon.interneuron']['mean'];x=s[k]['metrics']['reach_max.axon.interneuron']['mean']
    a.scatter([l],[x],c=c,s=50,zorder=3); a.annotate(f'{k} ({x:.0f} um)',(l,x),textcoords='offset points',xytext={'s0024':(-8,6),'s0029':(-8,-16),'s0009':(-10,-16)}[k],fontsize=8,ha='right' if k!='s0024' else 'right')
a.set_xscale('log'); a.set_xlabel('interneuron axon length (um, log)'); a.set_ylabel('interneuron axon reach, max (um)')
a.set_title('Reach >= 390 um needs axons 4-10x the natural length',fontsize=10.5)
a.legend(fontsize=7,loc='lower right',frameon=False)
a.text(0.02,0.97,'7 of 30 growths stopped unfinished\n(s0001-3, s0018, s0021-23): no data, not plotted',transform=a.transAxes,fontsize=7,va='top',color='#444')
cap(f,'Measured (days_b, 23 finished). Only s0024/s0029 reach 390 um, at 203,000-226,000 um axon length.'); f.tight_layout(rect=(0,.05,1,1)); f.savefig(O+'fig1_arbors.png'); plt.close(f)
# fig2
f,a=fig()
for fn in sorted(glob.glob(R+'scale_a/dscan_all_*.json')):
    for k,v in json.load(open(fn)).items():
        r=[q for q in v['rows'] if q['p']>0]; a.plot([q['p'] for q in r],[q['spp'] for q in r],color=BL,alpha=.25,lw=.8)
a.plot([],[],color=BL,alpha=.6,label='76 grown networks (D_PP scan)')
a.add_patch(plt.Rectangle((0.02,2),0.08,6,fc=OR,alpha=.3,ec=OR,label='needed: p 2-10%, ~2 or more synapses/pair'))
a.axvspan(0.02,0.10,color=OR,alpha=.08)
a.set_xscale('log'); a.set_xlim(0.005,0.7); a.set_ylim(1,8); a.set_xlabel('Pyr->Pyr connection probability p'); a.set_ylabel('synapses per connected pair')
a.set_title('Synapses per pair rise only at high p',fontsize=10.5); a.legend(fontsize=7.5,frameon=False,loc='upper left')
a.text(0.0055,1.25,'max 1.39 at p <= 0.10',fontsize=7.5,color='#444')
cap(f,'Measured. Fit: spp-1 = exp(1.04) p^1.29; spp ~1.06 at p 0.05; spp 2 appears only at p ~0.19-0.25.'); f.tight_layout(rect=(0,.05,1,1)); f.savefig(O+'fig2_p_vs_spp.png'); plt.close(f)
# fig3
f,a=fig()
rows=[('Small groups (6-8 cells)\np 0.04-0.135, weights only',0,20,GR,'0/20 pass'),
('Control, hub-rich net\np 0.245 (cap on programmed input)',3,4,GR,'3/4 pass'),
('K=30-40 memories, 128 cells\np 0.09-0.10 (NES)',0,6,GR,'0/6 pass')]
y=np.arange(len(rows))[::-1]+1.2
for yi,(n,k,t,c,l) in zip(y,rows):
    a.barh(yi,100*k/t,color=BL,height=.5); a.text(100*k/t+2,yi,l,va='center',fontsize=8)
a.errorbar([57],[y[2]-.32],xerr=[[12],[12]],fmt='o',color=OR,ms=4,capsize=3); a.text(72,y[2]-.32,'partial recall 45-69%',fontsize=7.5,va='center',color='#9a6500')
for yi,t in ((0.5,'Needed (estimate): p ~0.15 at 128 cells'),(-0.15,'Needed (estimate): N >= 500 cells at p 0.10')):
    a.barh(yi,100,color='none',edgecolor=RD,hatch='///',height=.5); a.text(103,yi,'predicted complete',va='center',fontsize=7.5,color=RD)
    a.text(2,yi,t,va='center',fontsize=8,color='k',bbox=dict(fc='w',ec='none',alpha=.8,pad=1))
a.set_yticks(list(y)); a.set_yticklabels([r[0] for r in rows],fontsize=7.5); a.set_xlim(0,135); a.set_ylim(-.4,3.6)
for yy in (0.6,0.0): pass
a.set_xlabel('memory sets that complete (% of sets tested)'); a.set_title('Recall outcomes: nothing at realistic p completes',fontsize=10.5)
cap(f,'Bars measured (NES). Hatched = model estimate, not tested in NES (offline cascade, recalibrated).'); f.tight_layout(rect=(0,.05,1,1)); f.savefig(O+'fig3_memory_ladder.png'); plt.close(f)
# fig4
f,(a,b)=plt.subplots(1,2,figsize=(6,3.733),dpi=150,gridspec_kw={'width_ratios':[1,1.1]})
a.fill_between([0,4],0,.11,color=BL,alpha=.35,step=None); a.text(2,.14,'0-0.11\n(0-4 cued)',ha='center',fontsize=6.5)
a.plot([5,6,7,8],[.23,.77,.95,1.0],'o-',color=BL); a.set_xlim(-.5,8.6); a.set_ylim(0,1.12)
for x,yv,t in ((5,.23,'0.23'),(6,.77,'0.77'),(7,.95,'0.95')): a.annotate(t,(x,yv),xytext=(4,-11),textcoords='offset points',fontsize=7)
a.text(8,1.04,'>=8',ha='center',fontsize=7)
a.set_xlabel('cued in-neighbours of a member'); a.set_ylabel('P(member fires)'); a.set_title('Fires at ~6+ cued inputs',fontsize=9)
d=[]
for fn in glob.glob(R+'scale_a/k40/raw/raw_*_K40.json'): d+=list(json.load(open(fn))['indeg'].values())
d=np.array(d); b.hist(d,bins=np.arange(0,max(d)+2)-.5,color=BL); b.axvspan(7.5,9.5,color=OR,alpha=.35)
b.text(10,b.get_ylim()[1]*.95,'8-9 needed',ha='left',fontsize=7.5,va='top',color='#9a6500')
b.set_xlabel('member in-degree (Pyr->Pyr inputs)'); b.set_ylabel('members (3 sets, K=40)'); b.set_title(f'{100*np.mean(d>=8):.0f}% of members have d >= 8',fontsize=9)
f.suptitle('K=40 memories: members need ~6 cued inputs',fontsize=10.5,y=.98)
cap(f,'Measured (NES, pooled sims, n 4-169/bin). Feedback-inhibition explanation is interpretation. 75% cue gives ~0.75 d cued inputs.'); f.tight_layout(rect=(0,.06,1,.95)); f.savefig(O+'fig4_k40_threshold.png'); plt.close(f)
print('d>=8 frac',np.mean(d>=8),len(d))
