"""SSR equation 8,9 (Maier et al. 2025): epsilon=0, T=1. No network/API."""
import argparse,csv,json,math,statistics
from collections import defaultdict
from pathlib import Path

def lines(path):
 return [json.loads(x) for x in Path(path).read_text(encoding='utf-8').splitlines() if x.strip()]

def cosine(a,b):
 if not a or len(a)!=len(b) or not all(isinstance(x,(float,int)) and math.isfinite(x) for x in [*a,*b]):raise ValueError('invalid vector dimension or nonfinite')
 na=math.sqrt(sum(x*x for x in a));nb=math.sqrt(sum(x*x for x in b))
 if na==0 or nb==0:raise ValueError('zero vector')
 return min(1,max(-1,sum(x*y for x,y in zip(a,b))/(na*nb)))

def pmf(s):
 if len(s)!=5 or not all(math.isfinite(x) for x in s):raise ValueError('need five finite similarities')
 w=[x-min(s) for x in s];z=sum(w)
 if z<=1e-12:return [.2]*5,True
 p=[x/z for x in w]
 assert all(x>=0 for x in p) and abs(sum(p)-1)<1e-10
 return p,False

def mean(p):return sum((i+1)*x for i,x in enumerate(p))
def compute(v,anchors):
 if len(anchors)!=30:raise ValueError('need 6×5 anchors')
 sets=[]
 for k in range(6):
  s=[cosine(v,x) for x in anchors[k*5:k*5+5]];p,fallback=pmf(s)
  sets.append({'set':k+1,'similarity':s,'p':p,'fallback':fallback})
 p=[statistics.mean(x['p'][j] for x in sets) for j in range(5)]
 assert abs(sum(p)-1)<1e-10
 return {'p':p,'mean':mean(p),'top2':sum(p[3:]),'bottom2':sum(p[:2]),'sets':sets,'fallback_sets':sum(x['fallback'] for x in sets)}

def check_records(prompts,responses):
 ids=[x['request_id'] for x in prompts]
 if not ids or len(set(ids))!=len(ids):raise ValueError('empty or duplicate prompt IDs')
 expected=set(ids);seen={}
 for x in responses:
  k=x.get('request_id');s=x.get('response')
  if k in seen or k not in expected or not isinstance(s,str) or not s.strip():raise ValueError('empty, duplicate or unexpected response: '+str(k))
  seen[k]=x
 if set(seen)!=expected:raise ValueError(f'missing {len(expected-set(seen))} responses; do not impute')
 return seen

def summarize(rows):
 p=[statistics.mean(x['p'][i] for x in rows) for i in range(5)]
 return {'n':len(rows),'p':p,'mean':mean(p),'top2':sum(p[3:]),'bottom2':sum(p[:2])}

def run(prompts_file,responses_file,embedding_file,anchors_file,outdir):
 prompts=lines(prompts_file);resp=check_records(prompts,lines(responses_file))
 emb=json.loads(Path(embedding_file).read_text(encoding='utf-8'));texts=json.loads(Path(anchors_file).read_text(encoding='utf-8'))
 if not isinstance(emb.get('model'),str) or not emb['model'].strip():raise ValueError('embedding model metadata missing')
 if len(texts)!=6 or any(len(g)!=5 or any(not isinstance(t,str) or not t.strip() for t in g) for g in texts):raise ValueError('anchor text must be 6×5')
 vectors=emb['vectors'];anchor=[vectors[f'anchor:{k}:{j}'] for k in range(1,7) for j in range(1,6)]
 ids={p['respondent_id'] for p in prompts};concepts={p['concept_id'] for p in prompts}
 pairs={(p['respondent_id'],p['concept_id']) for p in prompts}
 if len(pairs)!=len(prompts) or len(pairs)!=len(ids)*len(concepts):raise ValueError('prompt matrix not complete/paired')
 rs=[]
 for p in prompts:
  k=p['request_id'];r=resp[k]
  d=compute(vectors['response:'+k],anchor)
  rs.append({'request_id':k,'respondent_id':p['respondent_id'],'concept_id':p['concept_id'],'segment':p.get('segment','未分群'),'response':r['response'],'generation_model':r.get('generation_model','未記錄'),'parameters':r.get('parameters',None),'generated_at':r.get('generated_at',None),**d})
 grouped=defaultdict(list);per_concept=defaultdict(list)
 for x in rs:
  per_concept[x['concept_id']].append(x);grouped[x['concept_id'],x['segment']].append(x)
 summaries=[]
 for c,a in sorted(per_concept.items()):summaries.append({'scope':'concept','concept_id':c,'segment':'全部',**summarize(a)})
 for (c,s),a in sorted(grouped.items()):summaries.append({'scope':'segment','concept_id':c,'segment':s,**summarize(a)})
 sensitivity={c:[statistics.mean(mean(x['sets'][k]['p']) for x in a) for k in range(6)] for c,a in sorted(per_concept.items())}
 matched={(x['respondent_id'],x['concept_id']):x for x in rs}
 cs=sorted(concepts);comparisons=[]
 for i,c in enumerate(cs):
  for v in cs[i+1:]:
   delta=[matched[p,v]['mean']-matched[p,c]['mean'] for p in ids]
   comparisons.append({'A':c,'B':v,'n':len(delta),'paired_mean_B_minus_A':statistics.mean(delta),'per_anchor_delta':[sensitivity[v][k]-sensitivity[c][k] for k in range(6)]})
 # leave-one-set-out: only a self-consistency diagnostic, not actual human accuracy.
 checks=[]
 for k in range(6):
  for j in range(5):
   ps=[]
   for h in range(6):
    if h!=k:ps.append(pmf([cosine(anchor[k*5+j],x) for x in anchor[h*5:h*5+5]])[0])
   p=[statistics.mean(a[i] for a in ps) for i in range(5)]
   checks.append({'heldout_set':k+1,'anchor_level':j+1,'mapped_mean':mean(p),'argmax':max(range(5),key=p.__getitem__)+1})
 out=Path(outdir);out.mkdir(parents=True,exist_ok=True)
 with open(out/'respondents.csv','w',encoding='utf-8-sig',newline='') as f:
  fields=['request_id','respondent_id','concept_id','segment','response','generation_model','parameters','generated_at','p1','p2','p3','p4','p5','mean','top2','bottom2','fallback_sets']
  w=csv.writer(f);w.writerow(fields)
  for x in rs:w.writerow([x[k] for k in fields[:8]]+x['p']+[x[k] for k in fields[-4:]])
 with open(out/'summary.csv','w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(['scope','concept_id','segment','n','p1','p2','p3','p4','p5','mean','top2','bottom2'])
  for x in summaries:w.writerow([x[k] for k in ['scope','concept_id','segment','n']]+x['p']+[x[k] for k in ['mean','top2','bottom2']])
 d={'warning':'Synthetic semantic intent mass; NOT actual conversion. Real-human calibration not performed by this script.','n_respondents':len(ids),'n_responses':len(rs),'embedding_metadata':{k:v for k,v in emb.items() if k!='vectors'},'anchors':texts,'epsilon':0,'temperature':1,'fallback_sets':sum(x['fallback_sets'] for x in rs),'comparisons':comparisons,'anchor_sensitivity':sensitivity,'anchor_checks':checks,'summary':summaries,'respondents':rs}
 (out/'details.json').write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
 print(f'{len(ids)} profiles, {len(rs)} responses; verified PMFs; {d["fallback_sets"]} uniform fallbacks. NOT market conversion.')

if __name__=='__main__':
 a=argparse.ArgumentParser();[a.add_argument(x) for x in ['prompts','responses','embeddings','anchors','output_dir']];r=a.parse_args()
 run(r.prompts,r.responses,r.embeddings,r.anchors,r.output_dir)
