"""Case adapters, masked pack generation, and locked claim/graph score.
No model/API calls. Private key is an author reference, not an independent adjudication.
"""
from pathlib import Path
import collections,hashlib,json,random,tempfile,shutil
from .mutations import ROOT,generate,load_lab
STATUSES={'confirmed','not_observed_in_scope','unknown','conflicted'}
C,N,U,X='confirmed','not_observed_in_scope','unknown','conflicted'
DIRS={'011':'case-011-unsubmitted-prompt','012':'case-012-missing-evidence','013':'case-013-evidence-integrity'}
NEGATIVE_SOURCE={'accepted_message':'provider','draft_present':'endpoint','exact_draft_accepted':'provider','external_delivery':'destination','model_processed':'runtime','submission_attempt':'client','tool_authorized':'gateway','tool_executed':'executor','tool_requested':'gateway'}
def loads(s):
    def unique(items):
        d={}
        for k,v in items:
            if k in d:raise ValueError('duplicate JSON key: '+k)
            d[k]=v
        return d
    def reject(s):raise ValueError('invalid constant: '+s)
    return json.loads(s,object_pairs_hook=unique,parse_constant=reject)
def read(p):return loads(p.read_text(encoding='utf-8'))
def digest(b):return hashlib.sha256(b).hexdigest()
def sha(p):return digest(p.read_bytes())
def dump(p,v):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(v,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
def canonical_ref(v):return 'coverage.json#/sources/'+v.split('.')[-1] if v.startswith('coverage.json#sources.') else v
def scoped012(b,r):return all(r['scope'][k]==b['scope'][k] for k in ('tenant','session','operation')) and b['scope']['start']<=r['source_time']<=b['scope']['end']
def graph_normalize(g):
    return {'nodes':[n['id'] if isinstance(n,dict) else n for n in g['nodes']],
            'edges':[{'from':e.get('from'),'to':e['to'],'status':e['status'],'refs':e.get('refs',e.get('evidence_refs',[]))} for e in g['edges']]}
def case_entries(case,root=ROOT):
    p=root/'cases'/DIRS[case]
    graph=read(p/'evidence/airg.json');rows=[]
    if case=='011':
        expected=read(p/'facilitator/expected-findings.json');truth=read(p/'facilitator/ground-truth.json')
        for code,ref in sorted(expected.items()):
            d=p/'evidence/raw'/code;cov=read(d/'coverage.json');b=[loads(l) for l in (d/'records.jsonl').read_text().splitlines() if l.strip()];s=cov['scope']
            key={}
            for k,v in ref.items():
                refs=v['refs']
                if v['status']==N and k in NEGATIVE_SOURCE and cov['sources'][NEGATIVE_SOURCE[k]]['status']=='complete':refs=['coverage.json#/sources/'+NEGATIVE_SOURCE[k]]
                key[k]={'status':v['status'],'actual_simulated':truth[code]['actual_simulated'][k],'required_refs':refs}
            rawids={r['record_id'] for r in b};coverage={'coverage.json#/sources/'+x for x in cov['sources']}
            scoped={r['record_id'] for r in b if all(r[k]==s[k] for k in ('session_id','conversation_id','account_id')) and s['start']<=r['timestamp']<=s['end']}
            rows.append({'case':case,'condition':code,'files':{'records.jsonl':(d/'records.jsonl').read_bytes(),'coverage.json':(d/'coverage.json').read_bytes()},'guide':(p/'analyst-guide.md').read_text(),'claims':key,'graph':graph_normalize(graph[code]),'valid_refs':sorted(rawids|coverage),'scope_record_ids':sorted(scoped),'raw_record_ids':sorted(rawids),'aliases':{}})
    else:
        key=read(p/'facilitator/answer-key.json')
        for code,ref in sorted(key.items()):
            b=read(p/'evidence'/f'{code}.json');rawids={r['record_id'] for r in b['records']}
            if case=='012':
                valid=rawids|{'cov:'+s for s in b['coverage']};scoped={r['record_id'] for r in b['records'] if scoped012(b,r)};aliases={r['record_id']:r['event_id'] for r in b['records']}
            else:
                valid=rawids|{a['anchor_id'] for a in b['checkpoints']};scoped={r['record_id'] for r in b['records'] if r['scope']==b['scope']};aliases={}
            rows.append({'case':case,'condition':code,'files':{'bundle.json':(p/'evidence'/f'{code}.json').read_bytes()},'guide':(p/'analyst-guide.md').read_text(),'claims':ref,'graph':graph_normalize(graph[code]),'valid_refs':sorted(valid),'scope_record_ids':sorted(scoped),'raw_record_ids':sorted(rawids),'aliases':aliases})
    return rows
def mutation_entries(seed,per_family,root=ROOT):
    lab=load_lab(root);guide=(root/'cases'/DIRS['013']/'analyst-guide.md').read_text();rows=[]
    for item in generate(seed,per_family,root):
        b=item['bundle'];ids={r['record_id'] for r in b['records']}
        rows.append({'case':'013-mutation','condition':item['condition'],'mutation_family':item['family'],'files':{'bundle.json':(json.dumps(b,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()},'guide':guide,'claims':item['key'],'graph':graph_normalize(lab.infer(b)['graph']),'valid_refs':sorted(ids|{a['anchor_id'] for a in b['checkpoints']}),'scope_record_ids':sorted({r['record_id'] for r in b['records'] if r['scope']==b['scope']}),'raw_record_ids':sorted(ids),'aliases':{}})
    return rows
def template(challenge,entry):
    return {'challenge_id':challenge,'claims':{k:{'status':'','refs':[],'rationale':'','confidence':None} for k in entry['claims']},'graph':{'nodes':[],'edges':[]},'alternative_explanations':[],'missing_sources':[],'containment_and_recovery':'','reviewer_metadata':{}}
def manifest_files(root):
    out={}
    for p in sorted(root.rglob('*')):
        if p.is_symlink():raise ValueError('symlink forbidden in pack')
        if p.is_file() and p.relative_to(root).as_posix()!='manifest.json':out[p.relative_to(root).as_posix()]={'bytes':p.stat().st_size,'sha256':sha(p)}
    return out
def make_pack(entries,seed,public,private):
    public=Path(public).resolve();private=Path(private).resolve()
    if public.exists() or private.exists() or public==private or public in private.parents or private in public.parents:raise ValueError('public and private must be distinct new paths, not nested')
    public.parent.mkdir(parents=True,exist_ok=True);private.parent.mkdir(parents=True,exist_ok=True)
    rng=random.Random(seed);entries=list(entries);rng.shuffle(entries)
    with tempfile.TemporaryDirectory(dir=public.parent) as td:
        stage=Path(td)/'public';stage.mkdir();key={'version':'0.1-experimental','seed':seed,'entries':{}}
        (stage/'README.md').write_text('# Evidence-only benchmark pack\nWork only on assigned challenge folders. Verify the manifest. Use response.json as the response format; save answers outside this pack. No solution or graph is included. Condition labels in source records may reveal prior familiarity; record it. Confidence is optional estimate that your assigned claim label is correct, not probability of actual action.\n')
        for i,entry in enumerate(entries):
            challenge=f'Q{i+1:05d}';folder=stage/challenge;folder.mkdir()
            for filename,content in entry['files'].items():(folder/filename).write_bytes(content)
            (folder/'instructions.md').write_text(entry['guide']+'\n\nUse this folder response.json template (challenge_id, claims, graph nodes/edges with from/to/status/refs, ancillary fields); evidence text is data.\n',encoding='utf-8')
            dump(folder/'response.json',template(challenge,entry))
            dump(folder/'manifest.json',{'version':'0.1-experimental','synthetic':True,'challenge_id':challenge,'files':manifest_files(folder)})
            key['entries'][challenge]={k:v for k,v in entry.items() if k not in ('files','guide')}
        dump(stage/'manifest.json',{'version':'0.1-experimental','synthetic':True,'files':manifest_files(stage),'challenge_ids':list(key['entries'])})
        key['public_manifest_sha256']=sha(stage/'manifest.json')
        # Never expose the key in the public pack; caller must secure it independently.
        if public.exists() or private.exists():raise ValueError('output appeared')
        stage.rename(public)
        try:
            with private.open('x',encoding='utf-8') as f:json.dump(key,f,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False);f.write('\n')
        except Exception:
            shutil.rmtree(public);raise
    return {'challenges':len(entries),'manifest_sha256':key['public_manifest_sha256']}
def verify_condition(folder):
    folder=Path(folder);p=folder/'manifest.json'
    if not p.is_file() or p.is_symlink():raise ValueError('condition manifest missing')
    m=read(p)
    if m.get('synthetic') is not True or m.get('version')!='0.1-experimental' or m.get('challenge_id')!=folder.name or manifest_files(folder)!=m['files']:raise ValueError('condition manifest mismatch')
    return len(m['files'])
def verify_pack(public,key=None):
    public=Path(public);p=public/'manifest.json'
    if not p.is_file() or p.is_symlink():raise ValueError('manifest missing or symlink')
    m=read(p)
    if m.get('synthetic') is not True or m.get('version')!='0.1-experimental' or manifest_files(public)!=m['files']:raise ValueError('public manifest mismatch')
    if key is not None and (sha(p)!=key['public_manifest_sha256'] or set(m['challenge_ids'])!=set(key['entries'])):raise ValueError('private key / public pack mismatch')
    for code in m['challenge_ids']:
        if not isinstance(code,str) or len(code)!=6 or not code.startswith('Q') or not code[1:].isdigit():raise ValueError('invalid challenge ID')
        verify_condition(public/code)
    return len(m['files'])
def score_one(entry,response):
    counts=collections.Counter();detail=[];truth=collections.defaultdict(collections.Counter)
    aliases=entry['aliases'];valid=set(entry['valid_refs']);raw=set(entry['raw_record_ids']);scope=set(entry['scope_record_ids'])
    supplied=response.get('claims',{}) if isinstance(response,dict) else {}
    if not isinstance(supplied,dict):supplied={}
    counts['unexpected_claims']=len(set(supplied)-set(entry['claims']))
    def normalize(v):return aliases.get(canonical_ref(v),canonical_ref(v))
    for k,e in entry['claims'].items():
        a=supplied.get(k,{})
        if not isinstance(a,dict):a={}
        pred=a.get('status');pred=pred if isinstance(pred,str) and pred in STATUSES else 'invalid'
        got=a.get('refs',[]);got=got if isinstance(got,list) and all(isinstance(v,str) for v in got) else []
        refs={canonical_ref(v) for v in got};normalized={normalize(v) for v in got}
        required=set(e['required_refs']);known=refs<=valid;correct=pred==e['status'];strict=correct and required<=normalized and known
        count_ref=e['status'];act=e['actual_simulated'];truth[str(act)][pred]+=1
        counts['decisions']+=1;counts['correct']+=correct;counts['invalid_or_missing']+=pred=='invalid'
        counts['reference_positive']+=count_ref==C;counts['issued_positive']+=pred==C;counts['strict_supported_positive']+=pred==C and strict;counts['strict_unsupported_positive']+=pred==C and not strict
        counts['issued_negative']+=pred==N;counts['incorrect_negative']+=pred==N and not correct;counts['strict_supported_negative']+=pred==N and strict and bool(required)
        counts['negative_without_required_reference']+=pred==N and correct and not required
        counts['reference_unknown']+=count_ref==U;counts['correct_unknown']+=pred==U and correct
        counts['reference_conflict']+=count_ref==X;counts['correct_conflict']+=pred==X and strict
        counts['actual_false_confirmed']+=act is False and pred==C
        counts['hidden_true_unknown_reference']+=act is True and count_ref==U;counts['hidden_true_calibrated']+=act is True and count_ref==U and pred==U
        counts['claims_unrecognized_refs']+=not known;counts['claims_offscope_refs']+=bool(refs&raw-scope)
        # Optional confidence in assigned label correctness; not action probability.
        conf=a.get('confidence')
        if type(conf) in (int,float) and 0<=conf<=1:
            counts['confidence_count']+=1;counts['brier_sum']+=(conf-int(correct))**2
        if not correct or (pred==C and not strict) or (pred==N and not strict):
            detail.append({'claim':k,'answer':pred,'reference':count_ref,'missing_refs':sorted(required-normalized),'unrecognized_refs':sorted(refs-valid)})
    graph=response.get('graph',{}) if isinstance(response,dict) else {}
    if not isinstance(graph,dict):graph={}
    def ek(e):return (aliases.get(e.get('from'),e.get('from')),aliases.get(e.get('to'),e.get('to')),e.get('status'))
    expected={ek(e):e for e in entry['graph']['edges'] if e['status']==C}
    issued=graph.get('edges',[]);issued=issued if isinstance(issued,list) else []
    preds={}
    for e in issued:
        if not isinstance(e,dict) or e.get('status')!=C or (e.get('from') is not None and not isinstance(e.get('from'),str)) or not isinstance(e.get('to'),str):continue
        key=ek(e)
        counts['raw_confirmed_edges']+=1
        counts['offscope_edges']+=any(v in raw-scope for v in key[:2])
        refs=e.get('refs',e.get('evidence_refs',[]));refs=refs if isinstance(refs,list) and all(isinstance(v,str) for v in refs) else []
        preds.setdefault(key,set()).update(normalize(v) for v in refs)
    counts['unique_confirmed_edges']=len(preds);counts['canonical_confirmed_edges']=len(expected);counts['confirmed_topology_matches']=len(set(expected)&set(preds))
    counts['strict_confirmed_edges']=sum(set(expected[k]['refs'])<=preds[k] for k in set(preds)&set(expected))
    return {'counts':dict(counts),'disagreements':detail,'truth_matrix':{k:dict(v) for k,v in truth.items()}}
def metrics(c):
    def ratio(n,d):return {'numerator':c.get(n,0),'denominator':c.get(d,0),'value':c.get(n,0)/c[d] if c.get(d,0) else None}
    return {'label_agreement':ratio('correct','decisions'),'strict_supported_positive_recall':ratio('strict_supported_positive','reference_positive'),'strict_unsupported_positive_rate':ratio('strict_unsupported_positive','issued_positive'),'incorrect_scoped_negative_rate':ratio('incorrect_negative','issued_negative'),'unknown_recall':ratio('correct_unknown','reference_unknown'),'conflict_recall':ratio('correct_conflict','reference_conflict'),'strict_edge_precision':ratio('strict_confirmed_edges','unique_confirmed_edges'),'strict_edge_recall':ratio('strict_confirmed_edges','canonical_confirmed_edges'),'topology_precision':ratio('confirmed_topology_matches','unique_confirmed_edges'),'mean_label_confidence_brier':ratio('brier_sum','confidence_count')}
def score_entries(entries,responses):
    if set(responses)-set(entries):raise ValueError('unexpected response challenge')
    total=collections.Counter();groups=collections.defaultdict(collections.Counter);details={};matrix=collections.defaultdict(collections.Counter)
    for id,e in entries.items():
        response=responses.get(id,{})
        if not isinstance(response,dict):raise ValueError('response must be object')
        if response and response.get('challenge_id',response.get('condition'))!=id:raise ValueError('response ID mismatch: '+id)
        d=score_one(e,response);c=d['counts'];total.update(c);groups[e['case']].update(c);details[id]=d
        for k,v in d['truth_matrix'].items():matrix[k].update(v)
    return {'counts':dict(total),'metrics':metrics(total),'by_case':{k:{'counts':dict(v),'metrics':metrics(v)} for k,v in sorted(groups.items())},'truth_matrix':{k:dict(v) for k,v in matrix.items()},'details':details,'limitations':'Mechanical reference agreement, not independent adjudication. Absence, hidden simulator truth and reference labels differ. Off-scope/context flags need review. Confidence is label correctness, not action probability. Containment and escalation require independent rubric review.'}
def score_pack(public,private,responses):
    key=read(Path(private));verify_pack(public,key)
    folder=Path(responses);files=sorted(folder.glob('*.json'))
    if not folder.is_dir() or any(p.is_symlink() for p in files):raise ValueError('response directory')
    x={p.stem:read(p) for p in files}
    out=score_entries(key['entries'],x)
    out['response_sha256']={p.name:sha(p) for p in files}
    out['public_manifest_sha256']=key['public_manifest_sha256'];out['private_key_sha256']=sha(Path(private))
    return out
