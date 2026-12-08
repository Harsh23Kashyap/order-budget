"""Seal finite distribution families and fixed-order libraries before scoring."""
from pathlib import Path
import datetime,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
ORDERS=['mean','minimum','maximum','lower-half','upper-half','lower-median','left-heavy','right-heavy']
def main():
 target=ROOT/'inputs/cohort.json';assert not target.exists(),'Refusing to replace frozen cohort';cases=[]
 for d in [4,6,8,12]:
  for middle in [[1,4],[1,2],[3,4]]:
   for n in [2,3,4]:
    for alpha in [[1,10],[1,5],[1,4]]:
     for size in [2,4,8]:cases.append(dict(id=len(cases)+1,denominator=d,middle=middle,n=n,alpha=alpha,library=ORDERS[:size],probability_counts=[[i,j,d-i-j] for i in range(d+1) for j in range(d-i+1)],outcome_counts=[[i,j,n-i-j] for i in range(n+1) for j in range(n-i+1)]))
 b=(json.dumps(cases,separators=(',',':'))+'\n').encode();target.write_bytes(b);seal=dict(at=datetime.datetime.now(datetime.timezone.utc).isoformat(),cases=len(cases),distribution_assessments=sum(len(c['probability_counts']) for c in cases),cohort_sha256=hashlib.sha256(b).hexdigest(),protocol_sha256=hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest(),paper_sha256='207fb716e30cf31ed420b5f02467740261767ff3da6bfa88d88fc4d1cbb520e6',outcomes_examined=False);(ROOT/'inputs/seal.json').write_text(json.dumps(seal,indent=2)+'\n');print(json.dumps(seal,indent=2))
if __name__=='__main__':main()
