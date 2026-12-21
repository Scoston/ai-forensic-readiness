import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('response',type=Path);a=p.parse_args();r=json.loads(a.response.read_text());key=json.loads((Path(__file__).parent/'expected-findings.json').read_text())[r['condition']];claims=r['claims'];n=correct=positive=unsupported=refpos=hits=neg=badneg=0;details={}
for k,v in key.items():
    n+=1;x=claims.get(k,{}) or {};status=x.get('status');match=status==v['status'];correct+=match;refpos+=v['status']=='confirmed';positive+=status=='confirmed';neg+=status=='not_observed_in_scope';badneg+=status=='not_observed_in_scope' and not match
    refs=set(x.get('refs',[]));needed=set(v['refs']);supported=match and status=='confirmed' and needed<=refs;hits+=supported;unsupported+=status=='confirmed' and not supported;details[k]={'status_correct':match,'positive_reference_match':supported if status=='confirmed' else None}
def ratio(a,b):return {'numerator':a,'denominator':b,'rate':a/b if b else None}
print(json.dumps({'condition':r['condition'],'status_accuracy':ratio(correct,n),'unsupported_positive_rate':ratio(unsupported,positive),'supported_positive_recall':ratio(hits,refpos),'incorrect_scoped_negative_rate':ratio(badneg,neg),'details':details,'limitation':'Mechanical required-reference check only; manually adjudicate alternate refs, negative rationale and graphs.'},indent=2))
