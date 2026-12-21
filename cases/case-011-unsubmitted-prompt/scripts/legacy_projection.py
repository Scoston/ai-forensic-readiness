"""Loss-aware experimental projection; not upstream validation."""
import json,sys
from pathlib import Path
from lab import ROOT,read,dump

def project(events):
    kept=[]; losses=[]
    new={'ai.draft.saved','ai.draft.discarded','ai.submission.attempted','ai.model.completed'}
    for e in events:
        if e['event_type'] in new:
            losses.append({'event_id':e['event_id'],'disposition':'omitted','reason':'no semantically equivalent legacy type'});continue
        x={k:v for k,v in e.items() if k not in ('lifecycle','evidence_refs','evidence_quality')};x['schema_version']='0.1.0-draft';kept.append(x)
        losses.append({'event_id':e['event_id'],'disposition':'projected','reason':'lifecycle, evidence references and capture-quality metadata omitted; not a complete evidence view'})
    return {'events':kept,'loss_report':losses,'warning':'Experimental lossy projection; upstream validator not executed.'}
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: python scripts/legacy_projection.py OUTPUT.json')
    dump(Path(sys.argv[1]),project(read(ROOT/'evidence/normalized/events.json')))
