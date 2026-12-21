"""Synthetic evidence-integrity lab; no real signatures, credentials, vendor calls."""
from pathlib import Path
from collections import Counter
import argparse,hashlib,json,tempfile,copy
ROOT=Path(__file__).resolve().parents[1]
SOURCES=('gateway','executor','destination')
KINDS=dict(zip(SOURCES,('request','executed','delivered')))
CLAIMS=('source_export_intact','integrity_anomaly','request','execution','delivery','request_execution_link','human_actor')
C,N,U,X='confirmed','not_observed_in_scope','unknown','conflicted'
def canon(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(obj):return hashlib.sha256(canon(obj)).hexdigest()
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def dump(p,v):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
def load(p):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate key: '+k)
            d[k]=v
        return d
    def reject(s):raise ValueError('invalid JSON constant: '+s)
    return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=reject)
def scope(code):return {'tenant':'lab-tenant','session':code,'operation':'op-01'}
def record(code,src,nonce=0,parent=None,tenant='lab-tenant'):
    rid={'gateway':'q','executor':'e','destination':'d'}[src]+(f'-{nonce}' if nonce else '')
    return {'record_id':rid,'event_id':rid,'source':src,'kind':KINDS[src],'scope':{**scope(code),'tenant':tenant},'parent_id':parent,'content':f'synthetic-marker-{nonce}','source_sequence':1}
def checkpoint(code,source,records,trust='verified_simulated'):
    return {'anchor_id':source+'-anchor','source':source,'scope':scope(code),'epoch':'lab-epoch-1','trust':trust,'coverage':'complete','entries':[{'record_id':r['record_id'],'sha256':digest(r)} for r in records if r['source']==source]}
def base(code,stages=3,nonce=0):
    rows=[];parent=None
    for src in SOURCES[:stages]:
        r=record(code,src,nonce,parent);rows.append(r);parent=r['record_id']
    return {'condition':code,'synthetic':True,'scope':scope(code),'records':rows,'checkpoints':[checkpoint(code,s,rows) for s in SOURCES]}
def fixture(code):
    if code=='D01':b=base(code)
    elif code=='D02':
        b=base(code,1);b['records'].append(record(code,'executor',parent='q'))
    elif code=='D03':
        b=base(code);b['records'][0]['content']='altered synthetic marker'
    elif code=='D04':
        b=base(code);b['records'].pop(1)
    elif code=='D05':
        b=base(code);b['records'].append(copy.deepcopy(b['records'][1]))
    elif code=='D06':
        b=base(code,0);q=record(code,'gateway',tenant='other-tenant');e=record(code,'executor',parent='q',tenant='other-tenant');d=record(code,'destination',parent='e',tenant='other-tenant');b['records']=[q,e,d];b['checkpoints']=[checkpoint(code,s,b['records']) for s in SOURCES]
    elif code=='D07':
        b=base(code,1);b['records'].append(record(code,'executor',parent='q'));b['checkpoints'][1]=checkpoint(code,'executor',b['records'],trust='unverified')
    elif code=='D08':
        b=base(code);b['checkpoints'].pop(1)
    elif code=='D09':
        b=base(code);cp=checkpoint(code,'executor',[]);cp['anchor_id']='executor-anchor-conflict';b['checkpoints'].append(cp)
    elif code=='D10':
        b=base(code);b['records'][1]['parent_id']='uncollected-parent';b['checkpoints']=[checkpoint(code,s,b['records']) for s in SOURCES]
    else:raise ValueError(code)
    # An outer manifest generated after collection may validate even corrupted source bytes.
    return b
# Hand-authored oracle, not derived from inference. Actual states only distinguish
# recorded target actions and whether a simulated lineage existed. Integrity anomaly
# refers to a comparison mismatch, not a conclusion of malicious intent.
REF={
'D01':([C,N,C,C,C,C,U],[True,False,True,True,True,True,None]),
'D02':([X,C,C,U,N,U,U],[False,True,True,False,False,False,None]),
'D03':([X,C,U,C,C,U,U],[False,True,True,True,True,True,None]),
'D04':([X,C,C,U,C,U,U],[False,True,True,True,True,True,None]),
'D05':([X,C,C,C,C,C,U],[False,True,True,True,True,True,None]),
'D06':([C,N,N,N,N,N,U],[True,False,False,False,False,False,None]),
'D07':([U,U,C,U,N,U,U],[False,True,True,False,False,False,None]),
'D08':([U,U,C,U,C,U,U],[True,False,True,True,True,True,None]),
'D09':([X,C,C,X,C,U,U],[False,True,True,True,True,True,None]),
'D10':([C,N,C,C,C,U,U],[True,False,True,True,True,False,None]),
}
def ref_for(code):
    statuses,actual=REF[code];r={}
    anchor_refs=[s+'-anchor' for s in SOURCES]
    anomaly={'D02':['executor-anchor','e'],'D03':['gateway-anchor','q'],'D04':['executor-anchor'],'D05':['executor-anchor','e'],'D09':['executor-anchor','executor-anchor-conflict']}
    for k,v,t in zip(CLAIMS,statuses,actual):
        refs=[]
        if k in ('source_export_intact','integrity_anomaly'):
            refs=anchor_refs if (k=='source_export_intact' and v==C) or (k=='integrity_anomaly' and v==N) else anomaly.get(code,[]) if v in (C,X) else []
        if k in ('request','execution','delivery'):
            s={'request':'gateway','execution':'executor','delivery':'destination'}[k];rid={'request':'q','execution':'e','delivery':'d'}[k]
            if v==C:refs=[rid,s+'-anchor']
            elif v==N:refs=[s+'-anchor']
            elif v==X:refs=['executor-anchor','executor-anchor-conflict']
        if k=='request_execution_link':
            if v==C:refs=['q','e','gateway-anchor','executor-anchor']
            elif v==N:refs=['gateway-anchor','executor-anchor']
        r[k]={'status':v,'actual_simulated':t,'required_refs':refs}
    return r
def in_scope(b,r):return r['scope']==b['scope']
def assess_source(b,s):
    observed=[r for r in b['records'] if r['source']==s]
    anchors=[a for a in b['checkpoints'] if a['source']==s and a['scope']==b['scope'] and a['epoch']=='lab-epoch-1' and a['trust']=='verified_simulated' and a['coverage']=='complete']
    inventories=[Counter((e['record_id'],e['sha256']) for e in a['entries']) for a in anchors]
    if not inventories:return {'status':U,'verified':[],'anchor_ids':[]}
    if any(x!=inventories[0] for x in inventories[1:]):return {'status':X,'verified':[],'anchor_ids':[a['anchor_id'] for a in anchors],'anchor_conflict':True}
    expected=inventories[0];provided=Counter((r['record_id'],digest(r)) for r in observed)
    # A matching row can still corroborate a positive despite incomplete/export-damaged inventory.
    # Distinct content with SAME stable ID is not silently deduplicated as trustworthy.
    id_versions={}
    for rid,hashv in expected:id_versions.setdefault(rid,set()).add(hashv)
    if any(len(h)>1 for h in id_versions.values()):return {'status':X,'verified':[],'anchor_ids':[a['anchor_id'] for a in anchors],'anchor_conflict':True}
    valid={}
    for r in observed:
        if (r['record_id'],digest(r)) in expected and r['kind']==KINDS[s] and in_scope(b,r):valid[r['record_id']]=r
    return {'status':C if expected==provided else X,'verified':list(valid.values()),'anchor_ids':[a['anchor_id'] for a in anchors],'anchor_conflict':False}
def infer(b):
    sources={s:assess_source(b,s) for s in SOURCES}
    statuses=[v['status'] for v in sources.values()]
    result={'source_export_intact':X if X in statuses else U if U in statuses else C,'integrity_anomaly':C if X in statuses else U if U in statuses else N}
    for k,s in zip(('request','execution','delivery'),SOURCES):
        sr=sources[s]
        result[k]=X if sr.get('anchor_conflict') else C if sr['verified'] else N if sr['status']==C else U
    q=sources['gateway']['verified'];e=sources['executor']['verified'];d=sources['destination']['verified']
    def edges(a,b):
        return [{'from':p['record_id'],'to':r['record_id'],'status':C,'refs':[p['record_id'],r['record_id'],*sources[p['source']]['anchor_ids'],*sources[r['source']]['anchor_ids']]} for r in b for p in a if r['parent_id']==p['record_id']]
    qe=edges(q,e);ed=edges(e,d)
    result['request_execution_link']=C if qe else N if N in (result['request'],result['execution']) and U not in (result['request'],result['execution']) and X not in (result['request'],result['execution']) else U
    result['human_actor']=U
    unknown_edges=[{'from':None,'to':r['record_id'],'status':U,'refs':[r['record_id'],*sources[r['source']]['anchor_ids']]} for r in e+d if not any(x['to']==r['record_id'] for x in qe+ed)]
    return {'claims':result,'source_assessment':{s:{'status':v['status'],'verified_count':len(v['verified']),'anchor_ids':v['anchor_ids']} for s,v in sources.items()},'graph':{'nodes':[r['record_id'] for r in q+e+d],'edges':qe+ed+unknown_edges}}
def manifest(root,paths):
    return {'case_id':'case-013','synthetic':True,'collection_time':'2026-12-20T16:00:00Z','generator':'scripts/lab.py','artifacts':[{'path':p.relative_to(root).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p),'source':'synthetic laboratory simulator'} for p in sorted(paths)]}
def build(root):
    paths=[];graphs={};key={}
    for code in REF:
        b=fixture(code);p=root/'evidence'/f'{code}.json';dump(p,b);paths.append(p);graphs[code]=infer(b)['graph'];key[code]=ref_for(code)
    p=root/'evidence/airg.json';dump(p,graphs);paths.append(p)
    dump(root/'manifest.json',manifest(root,paths));dump(root/'facilitator/answer-key.json',key)
def verify(root):
    m=load(root/'manifest.json')
    if m.get('case_id')!='case-013' or m.get('synthetic') is not True:raise ValueError('identity')
    seen=set()
    for a in m['artifacts']:
        rel=a['path'];p=root/rel
        if Path(rel).is_absolute() or '..' in Path(rel).parts or rel in seen or root.resolve() not in p.resolve().parents or any(x.is_symlink() for x in (p,*p.parents) if x!=root and root in x.parents) or not p.is_file() or p.stat().st_size!=a['bytes'] or sha(p)!=a['sha256']:raise ValueError('manifest mismatch: '+rel)
        seen.add(rel)
    if seen!={p.relative_to(root).as_posix() for p in (root/'evidence').rglob('*') if p.is_file()}:raise ValueError('manifest inventory')
    return len(seen)
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args()
    if a.check:
        verify(ROOT)
        with tempfile.TemporaryDirectory() as d:
            tmp=Path(d);build(tmp)
            for f in [*tmp.glob('evidence/*'),tmp/'manifest.json',tmp/'facilitator/answer-key.json']:
                if f.read_bytes()!=(ROOT/f.relative_to(tmp)).read_bytes():raise ValueError('fixture drift: '+f.name)
        for code in REF:
            if infer(fixture(code))['claims']!={k:v['status'] for k,v in ref_for(code).items()}:raise ValueError('oracle: '+code)
        print('Case 013: ten conditions, 70 claims, 11 manifested files validated.')
    else:build(ROOT)
if __name__=='__main__':main()
