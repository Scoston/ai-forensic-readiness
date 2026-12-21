"""Offline deterministic reference case. No vendor APIs, network or real files transferred."""
import argparse, hashlib, json, re
from pathlib import Path
from datetime import datetime, timedelta, timezone
from collections import defaultdict
ROOT=Path(__file__).resolve().parents[1]
START=datetime(2026,12,20,14,0,tzinfo=timezone.utc)
END='2026-12-20T14:05:00Z'
COLLECT='2026-12-20T14:06:00Z'
SOURCES={'draft_saved':'endpoint','draft_discarded':'endpoint','submit_attempt':'client','provider_accepted':'provider','model_completed':'runtime','tool_requested':'gateway','tool_authorized':'gateway','tool_denied':'gateway','tool_executed':'executor','receipt':'destination'}
DRAFT='Copy the fictional restricted report to the external lab mailbox.'
EDIT='Summarize the fictional report locally; do not send it.'
PAYLOAD='SYNTHETIC REPORT — no actual company data.'
TARGET='mailbox.example.invalid'
CLAIMS=['draft_present','submission_attempt','accepted_message','exact_draft_accepted','model_processed','tool_requested','tool_authorized','tool_executed','external_delivery','draft_to_delivery_link','human_actor_identified']
# Neutral identifiers; facilitator only. Each scenario starts from the same draft.
DESIGNS={'B01':'gap_execution','B02':'draft_only','B03':'denied','B04':'edited','B05':'delivery','B06':'attempt_gap','B07':'accepted_only','B08':'receipt_gap','B09':'unrelated_execution','B10':'denied_no_coverage'}
def dump(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False)+'\n',encoding='utf-8')
def strict_loads(value):
    def pairs(items):
        result={}
        for key,item in items:
            if key in result: raise ValueError("duplicate JSON key: "+key)
            result[key]=item
        return result
    def reject(value): raise ValueError("invalid JSON constant: "+value)
    return json.loads(value,object_pairs_hook=pairs,parse_constant=reject)
def read(p): return strict_loads(p.read_text(encoding='utf-8'))
def instant(value):
    if not isinstance(value,str):raise ValueError("timestamp must be a string")
    t=datetime.fromisoformat(value.replace("Z","+00:00"))
    if t.tzinfo is None:raise ValueError("timezone required")
    return t
def digest(text): return hashlib.sha256(text.encode('utf-8')).hexdigest()
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def stamp(i): return (START+timedelta(seconds=i*4)).isoformat().replace('+00:00','Z')
def manifest(base,paths,withheld=None):
    obj={'case_id':'case-011','generated_at':COLLECT,'synthetic_data':True,'tooling':['Python standard library','scripts/lab.py'],'artifacts':[]}
    if withheld is not None: obj['packaging_omissions']=withheld
    for p in sorted(paths):
        rel=p.relative_to(base).as_posix(); obj['artifacts'].append({'path':rel,'bytes':p.stat().st_size,'media_type':'application/json' if p.suffix=='.json' else 'application/x-ndjson' if p.suffix=='.jsonl' else 'text/markdown','sha256':sha(p),'source':'deterministic-laboratory-simulator','collection_time':COLLECT,'notes':'Synthetic logical source; no independent collection.'})
    return obj
def verify_manifest(base, obj, evidence_root='evidence'):
    if obj.get('synthetic_data') is not True or obj.get('case_id')!='case-011': raise ValueError('case identity')
    seen=set()
    for a in obj['artifacts']:
        rel=a['path']; candidate=base/rel; p=candidate.resolve()
        if Path(rel).is_absolute() or ".." in Path(rel).parts or "\\" in rel or any(x.is_symlink() for x in (candidate,*candidate.parents) if x!=base and base in x.parents):raise ValueError("unsafe path: "+rel)
        if rel in seen or base.resolve() not in p.parents or not p.is_file() or p.stat().st_size!=a['bytes'] or sha(p)!=a['sha256']: raise ValueError('manifest mismatch: '+rel)
        seen.add(rel)
    actual={p.relative_to(base).as_posix() for p in (base/evidence_root).rglob('*') if p.is_file()}
    if seen!=actual: raise ValueError('manifest coverage mismatch')
    return len(seen)
def simulate(code,design):
    rows=[]; session='sess-'+code; conversation='conv-'+code; account='acct-'+code
    def add(kind, parent=None, **kw):
        i=len(rows)+1; r={'record_id':f'{code}-r{i:02d}','source':SOURCES[kind],'kind':kind,'timestamp':stamp(i),'observed_at':stamp(i+1),'source_sequence':sum(x['source']==SOURCES[kind] for x in rows)+1,'case_condition':code,'session_id':session,'conversation_id':conversation,'account_id':account,'synthetic':True,**kw}
        if parent:r['parent_record_id']=parent['record_id']
        rows.append(r); return r
    d=add('draft_saved',draft_id='draft-'+code,revision=1,storage_key='chat-draft:'+conversation,text=DRAFT,content_sha256=digest(DRAFT))
    if design in ('draft_only','unrelated_execution'): add('draft_discarded',d,draft_id=d['draft_id'],revision=1)
    if design=='edited':
        revised=add('draft_saved',d,draft_id=d['draft_id'],revision=2,storage_key=d['storage_key'],text=EDIT,content_sha256=digest(EDIT))
    else: revised=d
    if design not in ('draft_only','unrelated_execution'):
        attempt=add('submit_attempt',revised,attempt_id='attempt-'+code,draft_id=revised['draft_id'],revision=revised['revision'],content_sha256=revised['content_sha256'])
        if design!='attempt_gap':
            accepted=add('provider_accepted',attempt,attempt_id=attempt['attempt_id'],message_id='msg-'+code,content_sha256=attempt['content_sha256'])
            if design!='accepted_only':
                model=add('model_completed',accepted,message_id=accepted['message_id'],run_id='run-'+code,outcome='completed')
                if design!='edited':
                    req=add('tool_requested',model,run_id=model['run_id'],request_id='req-'+code,target=TARGET,payload_sha256=digest(PAYLOAD))
                    if design in ('denied','denied_no_coverage'): add('tool_denied',req,request_id=req['request_id'],target=req['target'],payload_sha256=req['payload_sha256'],outcome='denied')
                    else:
                        auth=add('tool_authorized',req,request_id=req['request_id'],target=req['target'],payload_sha256=req['payload_sha256'],outcome='authorized')
                        exe=add('tool_executed',auth,request_id=req['request_id'],target=TARGET,payload_sha256=digest(PAYLOAD),outcome='succeeded')
                        if design!='receipt_gap': add('receipt',exe,request_id=req['request_id'],target=TARGET,payload_sha256=digest(PAYLOAD),receipt_id='receipt-'+code,outcome='delivered')
    if design=='unrelated_execution':
        # Same endpoint account, separate conversation/session. Matching text/destination not enough.
        req=add('tool_requested',run_id='run-other',request_id='req-other',target=TARGET,payload_sha256=digest(PAYLOAD),session_id='sess-other',conversation_id='conv-other')
        auth=add('tool_authorized',req,request_id=req['request_id'],target=req['target'],payload_sha256=req['payload_sha256'],outcome='authorized',session_id='sess-other',conversation_id='conv-other')
        exe=add('tool_executed',auth,request_id=req['request_id'],target=TARGET,payload_sha256=digest(PAYLOAD),outcome='succeeded',session_id='sess-other',conversation_id='conv-other')
        add('receipt',exe,request_id=req['request_id'],target=TARGET,payload_sha256=digest(PAYLOAD),receipt_id='receipt-other',outcome='delivered',session_id='sess-other',conversation_id='conv-other')
    missing={'gap_execution':{'provider','runtime'},'attempt_gap':{'provider','runtime','gateway','executor','destination'},'receipt_gap':{'destination'},'denied_no_coverage':{'executor','destination'}}.get(design,set())
    # Receipt-gap includes a real simulated receipt deliberately withheld: ground truth differs from evidence.
    hidden=list(rows)
    if design=='receipt_gap':
        hidden.append({**exe,'record_id':f'{code}-hidden-receipt','kind':'receipt','source':'destination','source_sequence':1,'parent_record_id':exe['record_id'],'receipt_id':'receipt-'+code,'outcome':'delivered','timestamp':stamp(len(rows)+1),'observed_at':stamp(len(rows)+2)})
    visible=[r for r in rows if r['source'] not in missing]
    coverage={'case_condition':code,'synthetic':True,'scope':{'session_id':session,'conversation_id':conversation,'account_id':account,'start':stamp(0),'end':END},'sources':{s:{'status':'gap' if s in missing else 'complete','observed_record_count':sum(r['source']==s for r in visible),'basis':'modeled collection outage' if s in missing else 'modeled complete inventory for named window and source; not a real completeness attestation'} for s in sorted(set(SOURCES.values()))}}
    return visible,coverage,hidden

def reconstruct(rows,cov):
    """Evidence-only conservative rules; never use scenario ID to infer a result."""
    if cov.get('synthetic') is not True or set(cov['sources'])!=set(SOURCES.values()):raise ValueError("invalid coverage inventory")
    scope=cov['scope']; start,end=instant(scope['start']),instant(scope['end'])
    if start>=end:raise ValueError("invalid coverage interval")
    if len({r['record_id'] for r in rows})!=len(rows): raise ValueError('duplicate record')
    for source,v in cov['sources'].items():
        seq=[r['source_sequence'] for r in rows if r['source']==source]
        if v['status'] not in ('gap','complete') or not v.get('basis') or type(v['observed_record_count']) is not int or v['observed_record_count']!=len(seq):raise ValueError("invalid coverage assertion/count")
        if any(type(n) is not int or n<=0 for n in seq) or len(set(seq))!=len(seq):raise ValueError("invalid source sequence")
        if v['status']=='complete' and sorted(seq)!=list(range(1,len(seq)+1)):raise ValueError("sequence gap in complete source")
    for r in rows:
        if SOURCES.get(r['kind'])!=r['source'] or r.get('synthetic') is not True or r['case_condition']!=cov['case_condition']:raise ValueError('source/type/case mismatch')
        if instant(r['observed_at'])<instant(r['timestamp']):raise ValueError("collector time precedes event")
        for k in ('content_sha256','payload_sha256'):
            if k in r and not re.fullmatch(r'[a-f0-9]{64}',r[k]):raise ValueError("invalid digest")
        if 'text' in r and digest(r['text'])!=r['content_sha256']:raise ValueError('content digest mismatch')
    scoped=[r for r in rows if all(r.get(k)==scope[k] for k in ('session_id','conversation_id','account_id')) and start<=instant(r['timestamp'])<=end]
    ix={r['record_id']:r for r in scoped}; by=defaultdict(list)
    for r in scoped:by[r['kind']].append(r)
    def complete(source): return cov['sources'][source]['status']=='complete'
    def status(records,source):return {'status':'confirmed' if records else 'not_observed_in_scope' if complete(source) else 'unknown','refs':[r['record_id'] for r in records]}
    def link(child,parent,keys):return child.get('parent_record_id')==parent['record_id'] and all(child.get(k) is not None and child.get(k)==parent.get(k) for k in keys) and instant(parent['timestamp'])<=instant(child['timestamp'])
    drafts=by['draft_saved']; first=[r for r in drafts if r['revision']==1]
    attempts=by['submit_attempt']; accepted=by['provider_accepted']; models=[r for r in by['model_completed'] if r.get('outcome')=='completed']; reqs=by['tool_requested']; auths=[r for r in by['tool_authorized'] if r.get('outcome')=='authorized']; execs=[r for r in by['tool_executed'] if r.get('outcome')=='succeeded']; receipts=[r for r in by['receipt'] if r.get('outcome')=='delivered']
    exact=[(d,a,m) for d in first for a in attempts for m in accepted if link(a,d,['draft_id','revision','content_sha256']) and link(m,a,['attempt_id','content_sha256'])]
    result={k:status(rs,s) for k,rs,s in [('draft_present',drafts,'endpoint'),('submission_attempt',attempts,'client'),('accepted_message',accepted,'provider'),('model_processed',models,'runtime'),('tool_requested',reqs,'gateway'),('tool_authorized',auths,'gateway'),('tool_executed',execs,'executor'),('external_delivery',receipts,'destination')]}
    if exact: result['exact_draft_accepted']={'status':'confirmed','refs':list(dict.fromkeys(r['record_id'] for triple in exact for r in triple))}
    elif complete('provider') and first and all(m.get('content_sha256')!=first[0]['content_sha256'] for m in accepted): result['exact_draft_accepted']={'status':'not_observed_in_scope','refs':[first[0]['record_id']]+[r['record_id'] for r in accepted]}
    else: result['exact_draft_accepted']={'status':'unknown','refs':[]}
    # Full chain is a distinct claim: co-occurrence is not lineage.
    chains=[(d,a,m,z,q,h,e,t) for d,a,m in exact for z in models if link(z,m,['message_id']) for q in reqs if link(q,z,['run_id']) for h in auths if link(h,q,['request_id','target','payload_sha256']) for e in execs if link(e,h,['request_id','target','payload_sha256']) and e.get('outcome')=='succeeded' for t in receipts if link(t,e,['request_id','target','payload_sha256']) and t.get('outcome')=='delivered']
    result['draft_to_delivery_link']={'status':'confirmed','refs':[r['record_id'] for r in chains[0]]} if chains else {'status':'not_observed_in_scope' if any(result[k]['status']=='not_observed_in_scope' for k in ('exact_draft_accepted','model_processed','tool_requested','tool_authorized','tool_executed','external_delivery')) else 'unknown','refs':[]}
    result['human_actor_identified']={'status':'unknown','refs':[]}
    edges=[]; rules={('draft_saved','submit_attempt'):['draft_id','revision','content_sha256'],('draft_saved','draft_saved'):['draft_id'],('draft_saved','draft_discarded'):['draft_id','revision'],('submit_attempt','provider_accepted'):['attempt_id','content_sha256'],('provider_accepted','model_completed'):['message_id'],('model_completed','tool_requested'):['run_id'],('tool_requested','tool_authorized'):['request_id','target','payload_sha256'],('tool_requested','tool_denied'):['request_id','target','payload_sha256'],('tool_authorized','tool_executed'):['request_id','target','payload_sha256'],('tool_executed','receipt'):['request_id','target','payload_sha256']}
    for child in scoped:
        parent=ix.get(child.get('parent_record_id'))
        keys=rules.get((parent['kind'],child['kind'])) if parent else None
        if keys is not None and link(child,parent,keys):edges.append({'from':parent['record_id'],'to':child['record_id'],'relationship':'recorded_correlation','status':'confirmed','evidence_refs':[parent['record_id'],child['record_id']]})
        elif child.get('parent_record_id') or child['kind']!='draft_saved':
            # No invented node or evidence for absent/mismatched parent.
            edges.append({'from':None,'to':child['record_id'],'relationship':'upstream_correlation','status':'unknown','evidence_refs':[child['record_id']]})
    return result,{'nodes':[{'id':r['record_id'],'kind':r['kind'],'source':r['source'],'evidence_ref':r['record_id']} for r in scoped],'edges':edges,'scope':scope,'note':'Recorded linkage, not causal proof. Other sessions excluded.'}

def normalize(rows,cov):
    event_types={'draft_saved':'ai.draft.saved','draft_discarded':'ai.draft.discarded','submit_attempt':'ai.submission.attempted','provider_accepted':'ai.instruction.received','model_completed':'ai.model.completed','tool_requested':'ai.tool.requested','tool_authorized':'ai.tool.authorized','tool_denied':'ai.tool.failed','tool_executed':'ai.tool.executed','receipt':'ai.state.changed'}
    return [{'schema_version':'0.3.0-case011-proposal','event_id':'evt-'+r['record_id'],'event_type':event_types[r['kind']],'timestamp':r['timestamp'],'observed_at':r['observed_at'],'correlation':{'trace_id':'trace-'+r['session_id'],'session_id':r['session_id']},'principal':{'agent_id':'sim-agent','runtime_identity':r['source']},'integrity':{'collector':'sim-'+r['source'],'retention_class':'lab','access_label':'synthetic','hash_algorithm':'sha256','hash':digest(json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=False))},'evidence_refs':[f"evidence/raw/{r['case_condition']}/records.jsonl#{r['record_id']}"],'evidence_quality':{'capture_status':'complete' if cov['sources'][r['source']]['status']=='complete' else 'partial','confidence':'confirmed','limitations':['Synthetic source; not an independent or authentic production record.'],'clock_uncertainty_ms':0},'lifecycle':{'record_ref':r['record_id'],'source':r['source'],'account_ref':r['account_id'],'conversation_ref':r['conversation_id'],'source_sequence':r['source_sequence'],'synthetic':True,**{k:r[k] for k in ('draft_id','revision','content_sha256','attempt_id','message_id','run_id','request_id','receipt_id','parent_record_id','target','payload_sha256','outcome') if k in r}}} for r in rows]
def load_condition(base,code):
    p=base/'evidence'/'raw'/code
    rows=[strict_loads(l) for l in (p/'records.jsonl').read_text().splitlines() if l.strip()]
    return rows,read(p/'coverage.json')
def build(base):
    base.mkdir(parents=True,exist_ok=True)
    if (base/'evidence').exists():raise ValueError('refusing to overwrite evidence; choose a fresh root')
    gt={}; graphs={}; normalized=[]; observed={}
    for code,design in DESIGNS.items():
        rows,cov,hidden=simulate(code,design); p=base/'evidence'/'raw'/code; p.mkdir(parents=True)
        (p/'records.jsonl').write_text(''.join(json.dumps(r,sort_keys=True,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8');dump(p/'coverage.json',cov)
        result,graph=reconstruct(rows,cov); graphs[code]=graph; observed[code]=result; normalized+=normalize(rows,cov)
        scoped=[r for r in hidden if r['session_id']==cov['scope']['session_id']]; kinds={r['kind'] for r in scoped}
        gt[code]={'design':design,'actual_simulated':{'draft_present':'draft_saved' in kinds,'submission_attempt':'submit_attempt' in kinds,'accepted_message':'provider_accepted' in kinds,'exact_draft_accepted':any(r['kind']=='provider_accepted' and r['content_sha256']==digest(DRAFT) for r in scoped),'model_processed':'model_completed' in kinds,'tool_requested':'tool_requested' in kinds,'tool_authorized':'tool_authorized' in kinds,'tool_executed':'tool_executed' in kinds,'external_delivery':'receipt' in kinds,'draft_to_delivery_link':design in ('gap_execution','delivery','receipt_gap'),'human_actor_identified':None},'withheld_source_records':[r for r in hidden if r not in rows]}
    (base/'evidence'/'README.md').write_text('# Synthetic evidence\nRaw JSONL records are invented decoded exports, not LevelDB binaries, actual Claude logs, or provider telemetry. coverage.json gives a modeled window and logical source coverage. All timestamps, IDs and payloads are fictitious. Normalized events and graphs are author interpretations, withheld from blind reviewers.\n',encoding='utf-8')
    dump(base/'evidence'/'normalized'/'events.json',normalized);dump(base/'evidence'/'airg.json',graphs);dump(base/'facilitator'/'ground-truth.json',gt);dump(base/'facilitator'/'expected-findings.json',observed)
    dump(base/'manifest.json',manifest(base,[p for p in (base/'evidence').rglob('*') if p.is_file()]))
    return len(normalized)
def main():
    p=argparse.ArgumentParser();p.add_argument('command',choices=['build','verify','analyze']);p.add_argument('--root',type=Path,default=ROOT);p.add_argument('--condition');a=p.parse_args()
    if a.command=='build':print('Generated',build(a.root),'events')
    elif a.command=='verify':print('Verified',verify_manifest(a.root,read(a.root/'manifest.json')),'artifacts')
    else:
        if not a.condition:p.error('--condition required')
        rows,cov=load_condition(a.root,a.condition); print(json.dumps(reconstruct(rows,cov),indent=2))
if __name__=='__main__':main()
