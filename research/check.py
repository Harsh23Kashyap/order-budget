"""Independent sequence-enumeration verification of finite-family bound selection."""
from pathlib import Path
from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import prod,gcd
import argparse,hashlib,json,time
ROOT=Path(__file__).resolve().parents[1]
ORDERS=('mean','minimum','maximum','lower-half','upper-half','lower-median','left-heavy','right-heavy');METHODS=('fixed-mean','unadjusted-max','split-max')
def readq(x):
 assert isinstance(x,list) and len(x)==2 and all(type(a) is int for a in x) and x[1]>0 and gcd(*x)==1
 return Fraction(x[0],x[1])
def pair(x):return [x.numerator,x.denominator]
def statistic(sequence,a,name):
 values=sorted([Fraction(0),a,Fraction(1)][i] for i in sequence);n=len(values)
 if name=='mean':return sum(values)/n
 if name=='minimum':return values[0]
 if name=='maximum':return values[-1]
 if name=='lower-half':chosen=values[:(n+1)//2];return sum(chosen)/len(chosen)
 if name=='upper-half':chosen=values[n-(n+1)//2:];return sum(chosen)/len(chosen)
 if name=='lower-median':return values[(n-1)//2]
 if name=='left-heavy':return sum(value*(n-i) for i,value in enumerate(values))/sum(range(1,n+1))
 assert name=='right-heavy';return sum(value*(i+1) for i,value in enumerate(values))/sum(range(1,n+1))
@lru_cache(None)
def reference(d,a_num,a_den,n):
 grid=[v for v in product(range(d+1),repeat=3) if sum(v)==d];outcomes=[v for v in product(range(n+1),repeat=3) if sum(v)==n];sequences=list(product(range(3),repeat=n));a=Fraction(a_num,a_den);means=[(v[1]*a+v[2])/d for v in grid];outcome_index={v:i for i,v in enumerate(outcomes)};mass=[]
 for v in grid:
  numerators=[0]*len(outcomes)
  for seq in sequences:numerators[outcome_index[tuple(seq.count(k) for k in range(3))]]+=prod(v[k] for k in seq)
  assert sum(numerators)==d**n;mass.append([Fraction(z,d**n) for z in numerators])
 scores={o:[statistic(tuple(k for k,count in enumerate(v) for _ in range(count)),a,o) for v in outcomes] for o in ORDERS}
 return grid,outcomes,means,mass,scores

def metrics(cs,rs):
 out=dict(contexts=len(rs),distribution_assessments=sum(len(r['distributions']) for r in rs),methods={},increased_unadjusted_sample_outcomes=0)
 for r in rs:
  for b in r['bounds']:out['increased_unadjusted_sample_outcomes']+=readq(b['methods']['unadjusted-max'])>readq(b['methods']['fixed-mean'])
 for m in METHODS:
  contexts=assessments=0;worst=Fraction(0);short=Fraction(0)
  for c,r in zip(cs,rs):
   alpha=readq(c['alpha']);values=[readq(d['failure'][m]) for d in r['distributions']];contexts+=max(values)>alpha;assessments+=sum(v>alpha for v in values);worst=max(worst,max(values)/alpha);short=max(short,max(values)-alpha)
  out['methods'][m]=dict(contexts_above_alpha=contexts,distributions_above_alpha=assessments,max_failure_over_alpha=pair(worst),max_coverage_shortfall=pair(short))
 return out

def verify(cases,rows,summary):
 assert len(cases)==len(rows)==324
 expected_contexts=set(product([4,6,8,12],[(1,4),(1,2),(3,4)],[2,3,4],[(1,10),(1,5),(1,4)],[2,4,8]));actual=set();bound_records=0;order_bound_records=0;distribution_records=0;probability_fields=0;sequence_instances=0;expected_bound_fields=0
 for idx,(c,r) in enumerate(zip(cases,rows),1):
  assert c['id']==r['id']==idx;d=c['denominator'];n=c['n'];a=readq(c['middle']);alpha=readq(c['alpha']);library=c['library'];L=len(library);assert library==list(ORDERS[:L]);actual.add((d,tuple(c['middle']),n,tuple(c['alpha']),L));grid,outcomes,means,mass,scores=reference(d,*c['middle'],n)
  assert c['probability_counts']==[list(v) for v in grid] and c['outcome_counts']==[list(v) for v in outcomes];assert len(r['bounds'])==len(outcomes) and len(r['distributions'])==len(grid);sequence_instances+=len(grid)*3**n
  # Direct probability sums over independently constructed outcome masses.
  tails={o:[[sum((mass[k][j] for j,s in enumerate(scores[o]) if s>=observed),Fraction(0)) for observed in scores[o]] for k in range(len(grid))] for o in library}
  raw_values={o:[] for o in library};method_values={m:[] for m in METHODS}
  for j,(observed,b) in enumerate(zip(outcomes,r['bounds'])):
   assert b['id']==j+1 and b['counts']==list(observed) and b['scores']=={o:pair(scores[o][j]) for o in library}
   reconstructed={}
   for field,beta in [('individual',alpha),('split',alpha/L)]:
    assert set(b[field])==set(library);reconstructed[field]={}
    for o in library:
     candidates=[]
     for k,v in enumerate(grid):
      if tails[o][k][j]>beta:candidates.append((means[k],v,k))
     mean,v,k=min(candidates);expected=dict(value=pair(mean),witness_distribution=k+1,witness_counts=list(v),witness_tail=pair(tails[o][k][j]));assert b[field][o]==expected;reconstructed[field][o]=mean;order_bound_records+=1
   raw_order=sorted(library,key=lambda o:(-reconstructed['individual'][o],library.index(o)))[0];split_order=sorted(library,key=lambda o:(-reconstructed['split'][o],library.index(o)))[0]
   vals={'fixed-mean':reconstructed['individual']['mean'],'unadjusted-max':reconstructed['individual'][raw_order],'split-max':reconstructed['split'][split_order]}
   assert b['methods']=={m:pair(v) for m,v in vals.items()} and b['selected']=={'unadjusted-max':raw_order,'split-max':split_order}
   for m in METHODS:method_values[m].append(vals[m])
   for o in library:raw_values[o].append(reconstructed['individual'][o])
   bound_records+=1
  for k,(v,saved) in enumerate(zip(grid,r['distributions'])):
   assert saved['id']==k+1 and saved['counts']==list(v) and saved['mean']==pair(means[k]);assert saved['outcome_probabilities']==[pair(x) for x in mass[k]];probability_fields+=len(outcomes)
   failures={m:pair(sum((mass[k][j] for j,b in enumerate(method_values[m]) if b>means[k]),Fraction(0))) for m in METHODS};expected={m:pair(sum((b*mass[k][j] for j,b in enumerate(method_values[m])),Fraction(0))) for m in METHODS};individual={o:pair(sum((mass[k][j] for j,b in enumerate(raw_values[o]) if b>means[k]),Fraction(0))) for o in library}
   assert saved['failure']==failures and saved['expected_bound']==expected and saved['individual_failure']==individual
   assert all(readq(value)<=alpha for value in individual.values())
   assert readq(failures['fixed-mean'])<=alpha and readq(failures['split-max'])<=alpha;distribution_records+=1;expected_bound_fields+=3
 assert actual==expected_contexts
 total=metrics(cases,rows)
 for key,value in total.items():assert summary[key]==value
 assert set(summary['strata'])=={'denominator','middle','n','alpha','library'}
 for key,buckets in summary['strata'].items():
  assert set(buckets)=={json.dumps(c[key]) for c in cases}
  for label,value in buckets.items():
   selected=[(c,r) for c,r in zip(cases,rows) if json.dumps(c[key])==label];assert value==metrics([c for c,r in selected],[r for c,r in selected])
 return dict(passed=True,contexts=len(cases),distribution_assessments_checked=distribution_records,sample_outcome_records_checked=bound_records,individual_and_split_bound_witness_records_checked=order_bound_records,ordered_sequence_distribution_instances=sequence_instances,exact_outcome_probability_fields_checked=probability_fields,expected_bound_fields_checked=expected_bound_fields,all_fixed_orders_and_split_max_valid_on_declared_families=True,all_coverage_and_aggregate_strata_checked=True,independent_method='Ordered iid sample enumeration and integer probability products; separately recomputed score ranks, exact tail eligibility, minimum witnesses, argmax ties and coverage; no scorer imports')

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--results',type=Path,default=ROOT/'results');ap.add_argument('--report',type=Path,default=ROOT/'analysis/independent-validation.json');a=ap.parse_args();raw=(ROOT/'inputs/cohort.json').read_bytes();seal=json.loads((ROOT/'inputs/seal.json').read_text());assert hashlib.sha256(raw).hexdigest()==seal['cohort_sha256'];assert hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==seal['protocol_sha256'];b=(a.results/'study.json').read_bytes();summary=json.loads((a.results/'summary.json').read_text());assert hashlib.sha256(b).hexdigest()==summary['study_sha256'];start=time.perf_counter();report=verify(json.loads(raw),json.loads(b),summary);report['seconds']=time.perf_counter()-start;a.report.parent.mkdir(parents=True,exist_ok=True);a.report.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
