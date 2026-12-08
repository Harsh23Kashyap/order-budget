"""Package saved finite-family audits; no scientific rescoring."""
from pathlib import Path
from fractions import Fraction
import hashlib,json,shutil
ROOT=Path(__file__).resolve().parent;out=ROOT/'website';(out/'data').mkdir(parents=True,exist_ok=True);cases=json.loads((ROOT/'inputs/cohort.json').read_text());rows=json.loads((ROOT/'results/study.json').read_text());chunks={};index=[]
for start in range(0,len(cases),12):
 name=f'episodes-{start//12+1:02}.json';payload=[dict(context=c,result=r) for c,r in zip(cases[start:start+12],rows[start:start+12])];b=(json.dumps(payload,separators=(',',':'))+'\n').encode();(out/'data'/name).write_bytes(b);chunks[name]=dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
 for c,r in zip(cases[start:start+12],rows[start:start+12]):index.append(dict(id=c['id'],denominator=c['denominator'],middle=c['middle'],n=c['n'],alpha=c['alpha'],L=len(c['library']),raw_violations=sum(Fraction(*d['failure']['unadjusted-max'])>Fraction(*c['alpha']) for d in r['distributions']),split_violations=sum(Fraction(*d['failure']['split-max'])>Fraction(*c['alpha']) for d in r['distributions']),chunk=name))
(out/'data/index.json').write_text(json.dumps(dict(cases=index,chunks=chunks,summary=json.loads((ROOT/'results/summary.json').read_text()),seal=json.loads((ROOT/'inputs/seal.json').read_text())),separators=(',',':'))+'\n')
for f in (ROOT/'src').glob('*'):shutil.copy2(f,out/f.name)
shutil.copy2(ROOT/'PROTOCOL.md',out/'PROTOCOL.md');(out/'404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Context not found — Order Budget</title><body><h1>This route is outside the saved family.</h1><a href="/order-budget/">Return to Order Budget</a></body></html>\n');print('Built',len(chunks),'shards;',len(index),'contexts')
