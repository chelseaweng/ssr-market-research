"""Optional local ONNX embedding adapter. Requires preinstalled packages and model files. No downloads/calls."""
import argparse,hashlib,json
from pathlib import Path
from score_ssr import lines,check_records
import numpy as np
from tokenizers import Tokenizer
import onnxruntime as ort
p=argparse.ArgumentParser();[p.add_argument(k) for k in ['prompts','responses','anchors','model_dir','output']];p.add_argument('--model-id',default='sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2');p.add_argument('--revision',default='e8f8c211226b894fcb81acc59f3b34ba3efd5f42');a=p.parse_args()
requests=lines(a.prompts);responses=check_records(requests,lines(a.responses));anchors=json.loads(Path(a.anchors).read_text(encoding='utf-8'))
if len(anchors)!=6 or any(len(x)!=5 for x in anchors):raise ValueError('need 6x5 anchor sets')
root=Path(a.model_dir);tok=Tokenizer.from_file(str(root/'tokenizer.json'))
keys=[f'anchor:{k+1}:{j+1}' for k in range(6) for j in range(5)]+['response:'+x['request_id'] for x in requests]
texts=[t for g in anchors for t in g]+[responses[x['request_id']]['response'] for x in requests]
truncated=sum(len(tok.encode(t).ids)>128 for t in texts)
tok.enable_truncation(max_length=128);tok.enable_padding(pad_id=tok.token_to_id('<pad>'),pad_token='<pad>')
opts=ort.SessionOptions();opts.intra_op_num_threads=4;opts.inter_op_num_threads=1
sess=ort.InferenceSession(str(root/'model.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
vec=[]
for i in range(0,len(texts),16):
 x=tok.encode_batch(texts[i:i+16]);ids=np.array([z.ids for z in x],np.int64);mask=np.array([z.attention_mask for z in x],np.int64);types=np.array([z.type_ids for z in x],np.int64)
 h=sess.run(None,{'input_ids':ids,'attention_mask':mask,'token_type_ids':types})[0]
 v=(h*mask[:,:,None]).sum(1)/np.maximum(mask.sum(1)[:,None],1);v=v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-12);vec.extend(v.tolist())
def digest(fp):
 d=hashlib.sha256()
 with open(fp,'rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):d.update(chunk)
 return d.hexdigest()
out={'model':a.model_id,'revision':a.revision,'model_onnx_sha256':digest(root/'model.onnx'),'tokenizer_sha256':digest(root/'tokenizer.json'),'max_tokens':128,'truncated_count':truncated,'vectors':dict(zip(keys,vec))}
Path(a.output).write_text(json.dumps(out,ensure_ascii=False,allow_nan=False),encoding='utf-8');print('Embedded',len(keys),'texts; truncated:',truncated)
