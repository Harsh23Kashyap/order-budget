"""Exact finite-family ordered-bound construction and composition audit."""
from pathlib import Path
from fractions import Fraction as F
from functools import lru_cache
import argparse,hashlib,json,math,platform,sys,time
ROOT=Path(__file__).resolve().parents[1]
ORDERS=['mean','minimum','maximum','lower-half','upper-half','lower-median','left-heavy','right-heavy'];METHODS=['fixed-mean','unadjusted-max','split-max']
def q(x):return [x.numerator,x.denominator]
def frac(x):return F(*x)
def validate(c):
 assert type(c['n']) is int and c['n'] in [2,3,4]
 assert type(c['denominator']) is int and c['denominator'] in [4,6,8,12]
 assert c['middle'] in [[1,4],[1,2],[3,4]] and all(type(x) is int for x in c['middle'])
 assert c['alpha'] in [[1,10],[1,5],[1,4]] and all(type(x) is int for x in c['alpha'])
 assert len(c['library']) in [2,4,8] and c['library']==ORDERS[:len(c['library'])]
 d=c['denominator'];n=c['n']
 for key,total in [('probability_counts',d),('outcome_counts',n)]:
  assert c[key]==[[i,j,total-i-j] for i in range(total+1) for j in range(total-i+1)]
  assert all(type(x) is int for row in c[key] for x in row)
def score(counts,middle,order):
 n=sum(counts);x=[F(0)]*counts[0]+[middle]*counts[1]+[F(1)]*counts[2];k=(n+1)//2
 weights={'mean':[1]*n,'minimum':[1]+[0]*(n-1),'maximum':[0]*(n-1)+[1],'lower-half':[int(i<k) for i in range(n)],'upper-half':[int(i>=n-k) for i in range(n)],'lower-median':[int(i==(n-1)//2) for i in range(n)],'left-heavy':list(range(n,0,-1)),'right-heavy':list(range(1,n+1))}[order]
 return sum((v*w for v,w in zip(x,weights)),F(0))/sum(weights)
@lru_cache(None)
def table(d,a_num,a_den,n):
 middle=F(a_num,a_den);counts=[[i,j,d-i-j] for i in range(d+1) for j in range(d-i+1)];outcomes=[[i,j,n-i-j] for i in range(n+1) for j in range(n-i+1)];means=[F(k[1],d)*middle+F(k[2],d) for k in counts];masses=[]
 for k in counts:
  probs=[F(v,d) for v in k];row=[]
  for z in outcomes:row.append(F(math.factorial(n),math.prod(math.factorial(v) for v in z))*math.prod(p**v for p,v in zip(probs,z)))
  assert sum(row)==1;masses.append(row)
 scores={o:[score(z,middle,o) for z in outcomes] for o in ORDERS};tails={}
 for order,values in scores.items():tails[order]=[[sum((mass[j] for j,value in enumerate(values) if value>=observed),F(0)) for observed in values] for mass in masses]
 return counts,outcomes,means,masses,scores,tails

def run_case(c):
 validate(c);counts,outcomes,means,masses,scores,tails=table(c['denominator'],*c['middle'],c['n']);alpha=frac(c['alpha']);library=c['library'];adjusted=alpha/len(library);bound_rows=[];method_bounds={m:[] for m in METHODS};raw_by_order={o:[] for o in library}
 def bound(o,j,beta):
  candidates=[i for i in range(len(counts)) if tails[o][i][j]>beta];assert candidates
  witness=min(candidates,key=lambda i:(means[i],counts[i]));return dict(value=q(means[witness]),witness_distribution=witness+1,witness_counts=counts[witness],witness_tail=q(tails[o][witness][j]))
 for j,z in enumerate(outcomes):
  individual={o:bound(o,j,alpha) for o in library};split={o:bound(o,j,adjusted) for o in library}
  raw_order=max(library,key=lambda o:frac(individual[o]['value']));split_order=max(library,key=lambda o:frac(split[o]['value']));values={'fixed-mean':individual['mean']['value'],'unadjusted-max':individual[raw_order]['value'],'split-max':split[split_order]['value']}
  for m in METHODS:method_bounds[m].append(frac(values[m]))
  for o in library:raw_by_order[o].append(frac(individual[o]['value']))
  bound_rows.append(dict(id=j+1,counts=z,scores={o:q(scores[o][j]) for o in library},individual=individual,split=split,methods=values,selected={'unadjusted-max':raw_order,'split-max':split_order}))
 distributions=[]
 for i,k in enumerate(counts):
  failure={m:q(sum((mass for b,mass in zip(method_bounds[m],masses[i]) if b>means[i]),F(0))) for m in METHODS};expected={m:q(sum((b*mass for b,mass in zip(method_bounds[m],masses[i])),F(0))) for m in METHODS};individual_failure={o:q(sum((mass for b,mass in zip(raw_by_order[o],masses[i]) if b>means[i]),F(0))) for o in library}
  distributions.append(dict(id=i+1,counts=k,mean=q(means[i]),outcome_probabilities=[q(x) for x in masses[i]],failure=failure,expected_bound=expected,individual_failure=individual_failure))
 return dict(id=c['id'],bounds=bound_rows,distributions=distributions)

def summarize(cases,rows):
 def part(cs,rs):
  result=dict(contexts=len(rs),distribution_assessments=sum(len(r['distributions']) for r in rs),methods={},increased_unadjusted_sample_outcomes=sum(frac(b['methods']['unadjusted-max'])>frac(b['methods']['fixed-mean']) for r in rs for b in r['bounds']))
  for m in METHODS:
   bad_contexts=0;bad_dist=0;max_ratio=F(0);max_shortfall=F(0)
   for c,r in zip(cs,rs):
    alpha=frac(c['alpha']);fail=[frac(d['failure'][m]) for d in r['distributions']];bad_contexts+=any(x>alpha for x in fail);bad_dist+=sum(x>alpha for x in fail);max_ratio=max(max_ratio,max(fail)/alpha);max_shortfall=max(max_shortfall,max(fail)-alpha)
   result['methods'][m]=dict(contexts_above_alpha=bad_contexts,distributions_above_alpha=bad_dist,max_failure_over_alpha=q(max_ratio),max_coverage_shortfall=q(max_shortfall))
  return result
 summary=part(cases,rows);summary['strata']={}
 for key in ['denominator','middle','n','alpha','library']:
  summary['strata'][key]={}
  for value in sorted(set(json.dumps(c[key]) for c in cases)):
   sub=[(c,r) for c,r in zip(cases,rows) if json.dumps(c[key])==value];summary['strata'][key][value]=part([c for c,r in sub],[r for c,r in sub])
 summary['scope']='Exact complete authored finite distribution families, not all distributions on[0,1]; known composition correction, no novelty/MILP/performance claim';return summary

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=ROOT/'results');a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=True);assert not (a.output/'study.json').exists(),'Refusing to overwrite original study'
 b=(ROOT/'inputs/cohort.json').read_bytes();seal=json.loads((ROOT/'inputs/seal.json').read_text());assert hashlib.sha256(b).hexdigest()==seal['cohort_sha256'];assert hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==seal['protocol_sha256'];cases=json.loads(b);start=time.perf_counter();rows=[run_case(c) for c in cases];raw=(json.dumps(rows,separators=(',',':'))+'\n').encode();(a.output/'study.json').write_bytes(raw);summary=summarize(cases,rows);summary['study_sha256']=hashlib.sha256(raw).hexdigest();(a.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');(a.output/'execution.json').write_text(json.dumps(dict(python=sys.version,platform=platform.platform(),seconds=time.perf_counter()-start,command='python3 research/study.py',cases=len(cases)),indent=2)+'\n');print(json.dumps({k:v for k,v in summary.items() if k!='strata'},indent=2))
if __name__=='__main__':main()
