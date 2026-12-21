"""Compare deterministic evidence-aware rules with an intentionally unsafe heuristic."""
from pathlib import Path
import json
from lab import ROOT,CLAIMS,REFERENCE,C,N,U,X,oracle,fixture,infer
def baseline(b):
    kinds={r['kind'] for r in b['records']}
    out={k:C if v in kinds else N for k,v in [('request','request'),('authorization','authorized'),('execution','executed'),('delivery','delivered')]}
    out['request_execution_link']=C if out['request']==out['execution']==C else N
    out['request_before_execution']=C if out['request']==out['execution']==C else U
    out['human_actor']=U
    return out
def compare():
    report={}
    for name,fn in [('evidence_aware',lambda b:infer(b)['claims']),('unsafe_presence_only',baseline)]:
        mismatches=[];count={'correct':0,'decisions':0,'unsupported_confirmations':0,'incorrect_negatives':0}
        for code in REFERENCE:
            b=fixture(code);got=fn(b)
            for k in CLAIMS:
                expected=oracle(code)[k]['status'];actual=got[k]
                count['decisions']+=1;count['correct']+=actual==expected
                if actual!=expected:
                    count['unsupported_confirmations']+=actual==C
                    count['incorrect_negatives']+=actual==N
                    mismatches.append({'condition':code,'claim':k,'expected':expected,'predicted':actual})
        report[name]={'counts':count,'mismatches':mismatches}
    return report
if __name__=='__main__':print(json.dumps(compare(),indent=2,sort_keys=True))
