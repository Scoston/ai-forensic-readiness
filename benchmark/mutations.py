"""Seeded mutation campaign. Oracle written from mutation semantics, not inferred."""
from pathlib import Path
import importlib.util,random,copy,collections
ROOT=Path(__file__).resolve().parents[1]
def load_lab(root=ROOT):
    p=root/'cases/case-013-evidence-integrity/scripts/lab.py'
    spec=importlib.util.spec_from_file_location('case013_integrity_lab',p)
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
C,N,U,X='confirmed','not_observed_in_scope','unknown','conflicted'
FAMILIES=('clean','removed','altered','forged_empty_source','replay','missing_checkpoint','untrusted_checkpoint','conflicting_checkpoint','scope_collision','parent_substitution')
STAGES=('request','execution','delivery')
def generate(seed=1301,per_family=32,root=ROOT):
    if type(seed) is not int or type(per_family) is not int or not 1<=per_family<=1000:raise ValueError('invalid seed or count (1–1000 per family)')
    lab=load_lab(root);rng=random.Random(seed);items=[]
    for family in FAMILIES:
        for trial in range(per_family):
            code=f'M{len(items)+1:04d}'
            nonce=rng.randrange(1,10**8)
            stages=rng.randrange(0,4) if family in ('clean','scope_collision','missing_checkpoint','untrusted_checkpoint','conflicting_checkpoint') else rng.randrange(1,4)
            if family=='parent_substitution':stages=rng.randrange(2,4)
            if family=='forged_empty_source':stages=rng.randrange(0,3)
            b=lab.base(code,stages,nonce)
            actual={k:i<stages for i,k in enumerate(STAGES)}
            actual.update(source_export_intact=True,integrity_anomaly=False,request_execution_link=stages>=2,human_actor=None)
            expected={k:C if actual[k] else N for k in STAGES}
            expected.update(source_export_intact=C,integrity_anomaly=N,human_actor=U)
            target=None
            if family in ('removed','altered','replay'):
                index=rng.randrange(stages);target=lab.SOURCES[index];claim=STAGES[index]
                if family=='removed':b['records'].pop(index);expected[claim]=U
                elif family=='altered':
                    b['records'][index]['content']+=f':changed:{rng.randrange(10**6)}';expected[claim]=U
                else:b['records'].append(copy.deepcopy(b['records'][index]))
                expected.update(source_export_intact=X,integrity_anomaly=C);actual.update(source_export_intact=False,integrity_anomaly=True)
            elif family=='forged_empty_source':
                target=lab.SOURCES[stages];parent=b['records'][-1]['record_id'] if stages else None
                b['records'].append(lab.record(code,target,nonce,parent));expected[STAGES[stages]]=U
                expected.update(source_export_intact=X,integrity_anomaly=C);actual.update(source_export_intact=False,integrity_anomaly=True)
            elif family in ('missing_checkpoint','untrusted_checkpoint','conflicting_checkpoint'):
                i=rng.randrange(3);target=lab.SOURCES[i]
                if family=='missing_checkpoint':b['checkpoints'].pop(i)
                elif family=='untrusted_checkpoint':b['checkpoints'][i]['trust']='unverified'
                else:
                    # Flip inventory from empty to fake, or nonempty to empty; both claims modeled verified.
                    alt=lab.checkpoint(code,target,[] if i<stages else [lab.record(code,target,nonce)])
                    alt['anchor_id']=target+'-anchor-conflict';b['checkpoints'].append(alt)
                expected[STAGES[i]]=X if family=='conflicting_checkpoint' else U
                expected.update(source_export_intact=X if family=='conflicting_checkpoint' else U,integrity_anomaly=C if family=='conflicting_checkpoint' else U)
                if family=='conflicting_checkpoint':actual.update(integrity_anomaly=True) # underlying collected rows still intact; anchor disagreement is the anomaly
            elif family=='scope_collision':
                # An authenticated independent contextual record (same operation, other tenant)
                # is included in export inventory; no target event is created.
                i=rng.randrange(3);target=lab.SOURCES[i]
                fake=lab.record(code,target,nonce+1,tenant='other-tenant')
                b['records'].append(fake);b['checkpoints']=[lab.checkpoint(code,s,b['records']) for s in lab.SOURCES]
            elif family=='parent_substitution':
                target='executor';b['records'][1]['parent_id']='uncollected-'+str(nonce);b['checkpoints']=[lab.checkpoint(code,s,b['records']) for s in lab.SOURCES]
                actual['request_execution_link']=False
            # Parent link is an independent claim. Target absence plus other known absence/positive
            # excludes a scoped link; uncertainty/conflict about either prerequisite keeps unknown.
            pair=(expected['request'],expected['execution'])
            expected['request_execution_link']=U if family=='parent_substitution' or U in pair or X in pair else C if pair==(C,C) else N
            # Stable canonical key uses the known mutation, not infer(). Reference refs are independently
            # derived from the planned positive/negative observations and checkpoint list.
            refs={}
            for claim,src in zip(STAGES,lab.SOURCES):
                if expected[claim]==C:
                    refs[claim]=[lab.record(code,src,nonce)['record_id'],src+'-anchor']
                elif expected[claim]==N:refs[claim]=[src+'-anchor']
                elif expected[claim]==X:refs[claim]=[src+'-anchor',src+'-anchor-conflict']
            if expected['source_export_intact']==C:refs['source_export_intact']=[s+'-anchor' for s in lab.SOURCES]
            if expected['integrity_anomaly']==N:refs['integrity_anomaly']=[s+'-anchor' for s in lab.SOURCES]
            if expected['integrity_anomaly']==C:
                refs['integrity_anomaly']=[target+'-anchor']+([target+'-anchor-conflict'] if family=='conflicting_checkpoint' else [])
                refs['source_export_intact']=refs['integrity_anomaly']
            if expected['request_execution_link']==C:refs['request_execution_link']=[lab.record(code,s,nonce)['record_id'] for s in ('gateway','executor')]+['gateway-anchor','executor-anchor']
            if expected['request_execution_link']==N:refs['request_execution_link']=['gateway-anchor','executor-anchor']
            key={k:{'status':expected[k],'actual_simulated':actual[k],'required_refs':refs.get(k,[])} for k in lab.CLAIMS}
            items.append({'condition':code,'family':family,'target_source':target,'stages':stages,'bundle':b,'key':key})
    return items
def unsafe(bundle):
    # Intentionally unsafe control: package readable -> authentic, presence -> action,
    # missing -> absence, co-occurrence -> lineage; ignores anchors/scope.
    kinds={r['kind'] for r in bundle['records']}
    out={'source_export_intact':C,'integrity_anomaly':N,'human_actor':U}
    out.update({k:C if v in kinds else N for k,v in zip(STAGES,('request','executed','delivered'))})
    out['request_execution_link']=C if out['request']==out['execution']==C else N
    return out
def campaign(seed=1301,per_family=32,root=ROOT):
    lab=load_lab(root);rows=generate(seed,per_family,root);report={}
    for name,fn in [('evidence_aware',lambda b:lab.infer(b)['claims']),('unsafe_presence_only',unsafe)]:
        totals=collections.Counter();families=collections.defaultdict(collections.Counter)
        for item in rows:
            result=fn(item['bundle']);counts=families[item['family']]
            for k,e in item['key'].items():
                got=result[k];ok=got==e['status']
                for c in (totals,counts):
                    c['decisions']+=1;c['correct']+=ok;c['unsupported_confirmations']+=got==C and not ok;c['incorrect_negatives']+=got==N and not ok;c['simulator_false_confirmed']+=got==C and e['actual_simulated'] is False
        report[name]={'totals':dict(totals),'families':{k:dict(v) for k,v in sorted(families.items())}}
    return {'seed':seed,'per_family':per_family,'conditions':len(rows),'claim_decisions_per_implementation':len(rows)*7,'results':report,'limitations':'Deterministic authored synthetic tests; independent expectation tables and randomized parameters, not empirical AI or real-product behavior.'}
