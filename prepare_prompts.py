"""Create independent, randomized prompt matrix offline. No API call."""
import json,random,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('profiles');p.add_argument('concepts');p.add_argument('output');p.add_argument('--seed',type=int,default=251008338);a=p.parse_args()
ps=json.loads(Path(a.profiles).read_text(encoding='utf-8'));cs=json.loads(Path(a.concepts).read_text(encoding='utf-8'))
def ids(rows,key):
 out=[x[key] for x in rows]
 if not out or len(set(out))!=len(out) or any(not isinstance(x,str) or '|' in x or not x.strip() for x in out):raise ValueError('ID empty, duplicated or invalid')
 return out
ids(ps,'respondent_id');ids(cs,'concept_id')
system='你是一位虛構消費者。依提供的生活情境、需求、預算與概念內容，獨立以第一人稱自然回答是否考慮付費、下一步及原因。只寫一至三句，可拒絕、猶豫或接受；不評分、不提供百分比、不分類、不替品牌推銷、不編造使用經驗；不因人口特徵推定信念。'
out=[]
for x in ps:
 for c in cs:
  if not isinstance(c.get('stimulus'),str) or not c['stimulus'].strip():raise ValueError('missing concept stimulus')
  msg='虛構背景：'+json.dumps(x['context'],ensure_ascii=False)+'\n概念：'+c['stimulus']+'\n如果可按上述條件取得這個產品或服務，你對付費購買的想法是什麼？你會做什麼、為什麼？請用自己的話回答。'
  out.append({'request_id':x['respondent_id']+'|'+c['concept_id'],'respondent_id':x['respondent_id'],'concept_id':c['concept_id'],'segment':x.get('segment','未分群'),'messages':[{'role':'system','content':system},{'role':'user','content':msg}]})
random.Random(a.seed).shuffle(out)
with open(a.output,'w',encoding='utf-8') as f:
 for x in out:f.write(json.dumps(x,ensure_ascii=False)+'\n')
print(f'{len(ps)} profiles × {len(cs)} concepts = {len(out)} prompts. No calls made.')
