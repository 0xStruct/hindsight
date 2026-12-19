import re,sys,time,json,os
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer
from onnxruntime import SessionOptions,InferenceSession
from replay import evaluation_rows
import tiktoken
def chunks():
    groups={}
    for r in evaluation_rows():
        if not r['W']:continue
        groups.setdefault(r['W'],[]).append(r)
    for s,rows in groups.items():
        header=' | '.join(dict.fromkeys(r.get('D','')+' '+r.get('B','') for r in rows))[:180]
        words=s.split()
        ids=[r['A']+'-'+r['N'] for r in rows]
        for i in range(0,len(words),125):
            yield ids,header+'\n'+' '.join(words[i:i+150])
            if i+150>=len(words):break
def model():
    opt=SessionOptions()
    opt.intra_op_num_threads=5
    sess=InferenceSession('model_quantized.onnx',sess_options=opt,providers=['CPUExecutionProvider'])
    tokenizer=Tokenizer.from_file('tokenizer.json')
    tokenizer.enable_truncation(max_length=512)
    tokenizer.enable_padding()
    def encode(texts):
        batch=tokenizer.encode_batch(texts)
        inputs={k:np.array([getattr(t,field) for t in batch],dtype=np.int64) for k,field in [('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids')]}
        x=sess.run(None,{i.name:inputs[i.name] for i in sess.get_inputs()})[0][:,0]
        return x/np.linalg.norm(x,axis=1,keepdims=True)
    return encode
if __name__=='__main__':
    encode=model()
    rows=list(chunks())
    Path('chunks.json').write_text(json.dumps(rows))
    print(len(rows),flush=True)
    order=sorted(range(len(rows)),key=lambda i:len(rows[i][1]))
    x=np.zeros((len(rows),384),dtype=np.float32)
    start=time.time()
    for i in range(0,len(rows),16):
        ix=order[i:i+16]
        x[ix]=encode([rows[j][1] for j in ix])
        if i%800==0:print(i,time.time()-start,flush=True)
    np.save('vectors.npy',x)
