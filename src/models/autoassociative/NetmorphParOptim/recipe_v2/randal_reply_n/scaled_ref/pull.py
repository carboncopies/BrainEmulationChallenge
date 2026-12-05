import json,glob,statistics as st
RN='/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/'
K=['proportion.interneuron','cells_per_volume','length.axon.interneuron','length.dendrite.interneuron','length.dendrite.pyramidal','length.axon.pyramidal',
'reach_max.axon.interneuron','reach_max.dendrite.interneuron','reach_max.dendrite.pyramidal','reach_max.axon.pyramidal',
'conn_prob.pyramidal.to.pyramidal','conn_prob.pyramidal.to.interneuron','conn_prob.interneuron.to.pyramidal','conn_prob.interneuron.to.interneuron',
'syn_per_pair.pyramidal.to.pyramidal','syn_per_pair.pyramidal.to.interneuron','syn_per_pair.interneuron.to.pyramidal','syn_per_pair.interneuron.to.interneuron',
'syn_dendrite.pyramidal.from.interneuron','syn_dendrite.pyramidal.from.pyramidal','targets.interneuron.to.pyramidal','syn_dendrite.interneuron',
'ball_index.axon.interneuron','ball_index.axon.pyramidal','ball_index.dendrite.interneuron','ball_index.dendrite.pyramidal']
def load(f):
  m=json.load(open(f))['models'][0]; return m
nets={'V2T140':[RN+'overnight/grow/cards/V2T140_tester/results.json'],'G300W_D013':[RN+'overnight/grow/cards/G300W_D013_tester/results.json'],
'E4':sorted(glob.glob(RN+'faster_path/C_samples/tester/BASE_s*/results.json'))}
out={}
for n,fs in nets.items():
  ms=[load(f) for f in fs]
  print(n,len(fs),ms[0].get('region'),ms[0].get('info',{}).get('cells') if isinstance(ms[0].get('info'),dict) else '')
  row={}
  for k in K:
    v=[m['metrics'][k]['mean'] for m in ms if k in m['metrics'] and m['metrics'][k]['mean'] is not None]
    if v: row[k]=(st.mean(v), (min(v),max(v)) if len(v)>1 else None)
  out[n]=row
for k in K:
  print(k.ljust(42),'  '.join(f"{out[n][k][0]:.4g}"+(f"[{out[n][k][1][0]:.3g}-{out[n][k][1][1]:.3g}]" if out[n].get(k) and out[n][k][1] else '') if k in out[n] else '-' for n in out))
# also per-pyramid in-degree: count in-partners
for n,fs in nets.items():
  m=load(fs[0]); print(n,[x for x in m['metrics'] if 'deg' in x or 'partner' in x or 'targets' in x or 'sources' in x])
json.dump(out,open('/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/scaled_ref/pulled.json','w'),indent=1)
