"""Hand boundaries, invalid inputs, planted corruptions and preserved replay."""
from pathlib import Path
from fractions import Fraction
import argparse,copy,hashlib,json,subprocess,sys,tempfile,time
import study,check
ROOT=Path(__file__).resolve().parents[1]
def hand_context():
 return dict(id=1,denominator=4,middle=[1,2],n=2,alpha=[1,4],library=list(study.ORDERS),probability_counts=[[i,j,4-i-j] for i in range(5) for j in range(5-i)],outcome_counts=[[i,j,2-i-j] for i in range(3) for j in range(3-i)])
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--skip-replay',action='store_true');a=ap.parse_args();start=time.perf_counter();c=hand_context();r=study.run_case(c);by_counts={tuple(b['counts']):b for b in r['bounds']};groups=0
 assert all(v==[0,1] for v in by_counts[2,0,0]['methods'].values());groups+=1
 b=by_counts[0,0,2];assert b['individual']['mean']['value']==[3,4] and b['individual']['minimum']['value']==[3,4] and b['individual']['maximum']['value']==[1,4];groups+=1
 b=by_counts[0,2,0];assert b['individual']['minimum']['value']==[3,8] and b['individual']['minimum']['witness_counts']==[1,3,0] and b['individual']['minimum']['witness_tail']==[9,16];groups+=1
 # Equality at probability1/4 is excluded by the strict tail eligibility rule.
 counts,outcomes,means,mass,scores,tails=study.table(4,1,2,2);pi=counts.index([2,2,0]);xi=outcomes.index([0,2,0]);assert tails['minimum'][pi][xi]==Fraction(1,4);groups+=1
 d=next(d for d in r['distributions'] if d['counts']==[2,0,2]);mp={tuple(outcome):p for outcome,p in zip(c['outcome_counts'],d['outcome_probabilities'])};assert mp[2,0,0]==[1,4] and mp[1,0,1]==[1,2] and mp[0,0,2]==[1,4];groups+=1
 assert study.score([1,0,1],Fraction(1,2),'left-heavy')==Fraction(1,3) and study.score([1,0,1],Fraction(1,2),'right-heavy')==Fraction(2,3);groups+=1
 for b in r['bounds']:
  for order in c['library']:assert Fraction(*b['split'][order]['value'])<=Fraction(*b['individual'][order]['value'])
 assert by_counts[2,0,0]['selected']=={'unadjusted-max':'mean','split-max':'mean'};groups+=1
 d=next(d for d in r['distributions'] if d['counts']==[3,0,1]);assert d['mean']==[1,4] and d['failure']['fixed-mean']==[1,16];groups+=1
 for b in r['bounds']:assert b['scores']['minimum']==b['scores']['lower-half']==b['scores']['lower-median']
 assert len(c['library'])==8;groups+=1
 invalid=[]
 for field,value in [('n',True),('n',1),('denominator',3),('middle',[1,3]),('alpha',[True,4]),('alpha',[1,0]),('library',['mean','mean'])]:
  bad=copy.deepcopy(c);bad[field]=value;invalid.append(bad)
 bad=copy.deepcopy(c);bad['probability_counts'].pop();invalid.append(bad)
 bad=copy.deepcopy(c);bad['outcome_counts'][0]=[0,0,1];invalid.append(bad)
 for bad in invalid:
  try:study.run_case(bad)
  except AssertionError:pass
  else:raise AssertionError('Invalid context accepted')
 cases=json.loads((ROOT/'inputs/cohort.json').read_text());rows=json.loads((ROOT/'results/study.json').read_text());summary=json.loads((ROOT/'results/summary.json').read_text());mutants=[]
 def mutate(label,edit):
  rr=copy.deepcopy(rows);ss=copy.deepcopy(summary);edit(rr,ss)
  try:check.verify(cases,rr,ss)
  except AssertionError:mutants.append(label)
  else:raise AssertionError('Corruption survived: '+label)
 mutate('bound value',lambda r,s:r[0]['bounds'][0]['methods'].__setitem__('fixed-mean',[999,1]))
 mutate('tail witness',lambda r,s:r[0]['bounds'][0]['individual']['mean'].__setitem__('witness_tail',[0,1]))
 mutate('witness counts',lambda r,s:r[0]['bounds'][0]['individual']['mean'].__setitem__('witness_counts',[0,0,0]))
 mutate('argmax tie',lambda r,s:r[0]['bounds'][-1]['selected'].__setitem__('split-max','nonexistent'))
 mutate('outcome probability',lambda r,s:r[0]['distributions'][0]['outcome_probabilities'].__setitem__(0,[7,8]))
 mutate('failure probability',lambda r,s:r[0]['distributions'][0]['failure'].__setitem__('unadjusted-max',[1,1]))
 mutate('expected bound',lambda r,s:r[0]['distributions'][0]['expected_bound'].__setitem__('split-max',[1,1]))
 mutate('aggregate',lambda r,s:s['methods']['unadjusted-max'].__setitem__('contexts_above_alpha',999))
 hashes={n:hashlib.sha256((ROOT/'results'/n).read_bytes()).hexdigest() for n in ['study.json','summary.json']};replay=False
 if not a.skip_replay:
  with tempfile.TemporaryDirectory() as t:
   out=Path(t)/'fresh';subprocess.run([sys.executable,str(ROOT/'research/study.py'),'--output',str(out)],check=True,stdout=subprocess.DEVNULL)
   for n in hashes:assert (out/n).read_bytes()==(ROOT/'results'/n).read_bytes()
   subprocess.run([sys.executable,str(ROOT/'research/check.py'),'--results',str(out),'--report',str(ROOT/'analysis/control-replay-validation.json')],check=True,stdout=subprocess.DEVNULL)
  replay=True
 assert hashes=={n:hashlib.sha256((ROOT/'results'/n).read_bytes()).hexdigest() for n in hashes}
 report=dict(passed=True,hand_assertion_groups=groups,invalid_contexts_rejected=len(invalid),planted_corruptions_rejected=mutants,byte_identical_clean_replay=replay,originals_preserved=True,seconds=time.perf_counter()-start);(ROOT/'analysis').mkdir(exist_ok=True);(ROOT/'analysis/controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
