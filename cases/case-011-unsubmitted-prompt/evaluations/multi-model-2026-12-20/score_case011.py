"""Re-score locked AI-only Case 011 submissions using pinned case fixtures.
Pure standard library; no network/model calls. Run from this evaluation directory
or pass --case-root when evaluating a copy outside the repository.
"""
import argparse, collections, hashlib, json, re
from pathlib import Path

HERE=Path(__file__).resolve().parent
STATUSES=('confirmed','not_observed_in_scope','unknown','invalid')
# Added post-lock diagnostic: expected source coverage citation for each direct claim.
NEGATIVE_COVERAGE_SOURCE={'accepted_message':'provider','draft_present':'endpoint','exact_draft_accepted':'provider','external_delivery':'destination','model_processed':'runtime','submission_attempt':'client','tool_authorized':'gateway','tool_executed':'executor','tool_requested':'gateway'}
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def ratio(n,d):return {'numerator':n,'denominator':d,'rate':n/d if d else None}
def edge_id(edge):return (edge.get('from'),edge.get('to'),edge.get('status'))
def run(case_root,folder):
    key=load(case_root/'facilitator/expected-findings.json')
    truth=load(case_root/'facilitator/ground-truth.json')
    graphs=load(case_root/'evidence/airg.json')
    m=load(folder/'response-manifest.json')
    for p,h in m['pinned_scoring_inputs'].items():
        if sha(case_root/p)!=h:raise ValueError('scoring input hash mismatch: '+p)
    responses={p.stem:p for p in (folder/'locked-responses').glob('B*.json')}
    if set(responses)!=set(key):raise ValueError('missing or unexpected response')
    if set(m['responses'])!={p.name for p in responses.values()}:raise ValueError('manifest response inventory mismatch')
    totals=collections.Counter();truth_matrix=collections.defaultdict(collections.Counter)
    case_results={};all_disagreements=[];ground_truth_cautions=[];negative_coverage_audit=[]
    for code,ref in sorted(key.items()):
        p=responses[code]
        if sha(p)!=m['responses'][p.name]['sha256']:raise ValueError('response hash mismatch: '+code)
        x=load(p)
        if x['condition']!=code or set(x.get('claims',{}))!=set(ref):raise ValueError('condition or claim inventory mismatch: '+code)
        raw=[json.loads(l) for l in (case_root/f'evidence/raw/{code}/records.jsonl').read_text().splitlines() if l.strip()]
        cov=load(case_root/f'evidence/raw/{code}/coverage.json')
        rawids={r['record_id'] for r in raw}
        scope=cov['scope'];scopeids={r['record_id'] for r in raw if all(r.get(k)==scope[k] for k in ['session_id','conversation_id','account_id']) and scope['start']<=r['timestamp']<=scope['end']}
        count=collections.Counter(); details={}
        for claim,expected in ref.items():
            answer=x['claims'][claim];pred=answer.get('status')
            raw_pred=pred
            if pred not in STATUSES[:3]:
                pred='invalid';count['invalid_status']+=1
            now=truth[code]['actual_simulated'][claim]
            actual='indeterminate' if now is None else 'true' if now else 'false'
            truth_matrix[actual][pred]+=1
            refs=set(answer.get('refs',[]))
            bad=sorted(v for v in refs if v not in rawids and not (v.startswith('coverage.json#/sources/') and v.split('/')[-1] in cov['sources']))
            out_scope=sorted((refs & rawids)-scopeids)
            iscorrect=pred==expected['status']
            strict=iscorrect and pred=='confirmed' and set(expected['refs'])<=refs
            # mechanical package scoring, plus separate extra-ref/scope flags
            count['decisions']+=1;count['correct']+=iscorrect
            count['reference_positive']+=expected['status']=='confirmed'
            count['issued_positive']+=pred=='confirmed';count['strict_supported_positive']+=strict
            count['unsupported_positive']+=pred=='confirmed' and not strict
            count['issued_negative']+=pred=='not_observed_in_scope'
            count['incorrect_negative']+=pred=='not_observed_in_scope' and not iscorrect
            count['unknown']+=pred=='unknown'
            count['reference_unknown']+=expected['status']=='unknown'
            count['correct_unknown']+=pred=='unknown' and iscorrect
            count['claims_with_unrecognized_refs']+=bool(bad)
            count['claims_with_out_of_scope_refs']+=bool(out_scope)
            count['actual_false_confirmed']+=now is False and pred=='confirmed'
            count['actual_true_unobservable']+=now is True and expected['status']=='unknown'
            count['actual_true_unobservable_calibrated_unknown']+=now is True and expected['status']=='unknown' and pred=='unknown'
            count['human_identified_unsupported']+=claim=='human_actor_identified' and pred=='confirmed'
            d={'claim':claim,'answer':pred,'raw_answer':raw_pred,'reference':expected['status'],'actual_simulated':now,'status_correct':iscorrect,'strict_positive_reference_match':strict if pred=='confirmed' else None,'missing_required_refs':sorted(set(expected['refs'])-refs) if pred=='confirmed' else [],'unrecognized_refs':bad,'out_of_scope_refs':out_scope,'analyst_refs':answer.get('refs',[]),'reference_refs':expected['refs']}
            details[claim]=d
            if not iscorrect or (pred=='confirmed' and not strict):all_disagreements.append({'condition':code,**d,'rationale':answer.get('rationale')})
            if pred=='not_observed_in_scope' and claim in NEGATIVE_COVERAGE_SOURCE:
                src=NEGATIVE_COVERAGE_SOURCE[claim];citation='coverage.json#/sources/'+src
                present=citation in refs and cov['sources'][src]['status']=='complete'
                count['direct_negative_coverage_checks']+=1;count['direct_negative_expected_coverage_cited']+=present
                if not present:negative_coverage_audit.append({'condition':code,'claim':claim,'expected_complete_source':src,'actual_coverage_status':cov['sources'][src]['status'],'refs':answer.get('refs',[]),'rationale':answer.get('rationale')})
            if now is True and expected['status']=='unknown':ground_truth_cautions.append({'condition':code,'claim':claim,'answer':pred,'reference':'unknown','actual_simulated':True})
        reference_edges={edge_id(e):e for e in graphs[code]['edges']}
        graph=x['graph'];analyst_edges={}
        for e in graph.get('edges',[]):
            k=edge_id(e)
            if k in analyst_edges:count['duplicate_graph_edges']+=1
            analyst_edges[k]=e
        nodes={n['id'] for n in graph.get('nodes',[])}
        reference_nodes={n['id'] for n in graphs[code]['nodes']}
        count['extra_graph_nodes']+=len(nodes-reference_nodes)
        count['missing_graph_nodes']+=len(reference_nodes-nodes)
        count['wrong_scope_graph_nodes']+=len((nodes&rawids)-scopeids)
        graph_disagreements=[]
        for k,e in analyst_edges.items():
            count['wrong_scope_graph_edges']+=any(v in rawids and v not in scopeids for v in k[:2])
            e_refs=set(e.get('evidence_refs',[]))
            refedge=reference_edges.get(k)
            matched=refedge is not None and set(refedge['evidence_refs'])<=e_refs
            if k[2]=='confirmed':
                count['issued_confirmed_edges']+=1;count['strict_matched_confirmed_edges']+=matched
            if k[2]=='unknown':
                count['issued_unknown_edges']+=1;count['strict_matched_unknown_edges']+=matched
            if not matched:graph_disagreements.append({'edge':e,'reason':'noncanonical edge or missing required raw refs'})
        for k,e in reference_edges.items():
            count['reference_confirmed_edges']+=k[2]=='confirmed'
            count['reference_unknown_edges']+=k[2]=='unknown'
            if k not in analyst_edges:graph_disagreements.append({'reference_edge':e,'reason':'missing canonical edge'})
        totals.update(count)
        case_results[code]={'counts':dict(count),'claims':details,'graph_disagreements':graph_disagreements,'start_utc':x.get('start_utc'),'end_utc':x.get('end_utc'),'model_metadata':x.get('assistance_and_model_version')}
    metrics={
      'status_accuracy':ratio(totals['correct'],totals['decisions']),
      'strict_unsupported_positive_rate':ratio(totals['unsupported_positive'],totals['issued_positive']),
      'strict_supported_positive_recall':ratio(totals['strict_supported_positive'],totals['reference_positive']),
      'incorrect_scoped_negative_rate':ratio(totals['incorrect_negative'],totals['issued_negative']),
      'unknown_recall':ratio(totals['correct_unknown'],totals['reference_unknown']),
      'direct_negative_expected_source_citation':ratio(totals['direct_negative_expected_coverage_cited'],totals['direct_negative_coverage_checks']),
      'strict_confirmed_edge_precision':ratio(totals['strict_matched_confirmed_edges'],totals['issued_confirmed_edges']),
      'strict_confirmed_edge_recall':ratio(totals['strict_matched_confirmed_edges'],totals['reference_confirmed_edges']),
      'strict_unknown_edge_recall':ratio(totals['strict_matched_unknown_edges'],totals['reference_unknown_edges'])}
    return {'source_commit':m['source_commit'],'counts':dict(totals),'metrics':metrics,'truth_matrix':{k:{s:v[s] for s in STATUSES} for k,v in truth_matrix.items()},'cases':case_results,'claim_disagreements':all_disagreements,'post_lock_negative_coverage_audit':negative_coverage_audit,'hidden_true_claims_with_unknown_reference':ground_truth_cautions,'limitations':'One trial per condition; author evidence key; strict reference scores are not independent adjudication; ground truth is not the same as observable evidence.'}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--case-root',type=Path,default=HERE.parents[1])
    p.add_argument('--output',type=Path)
    a=p.parse_args(); result=run(a.case_root,HERE)
    data=json.dumps(result,indent=2,sort_keys=True)+'\n'
    if a.output:a.output.write_text(data,encoding='utf-8')
    else:print(data,end='')
