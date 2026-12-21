"""Re-run the original Case 011 scorer without modifying any original data."""
from pathlib import Path
import json, tempfile, shutil, sys, hashlib, argparse
from collections import Counter
import re
HERE=Path(__file__).resolve().parent
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(case_root,folder):
    from score_case011 import run as score_original
    m=load(folder/'response-manifest.json')
    arms={}
    assert set(m['arms'])=={f'{model}-{arm}' for model in ('astra','sol','terra') for arm in ('guided','minimal')}
    assert {p.name for p in (folder/'locked').iterdir() if p.is_dir()}==set(m['arms'])
    for arm,fs in sorted(m['arms'].items()):
        with tempfile.TemporaryDirectory() as d:
            t=Path(d); target=t/'locked-responses';target.mkdir()
            source=folder/'locked'/arm
            if {p.name for p in source.glob('*.json')}!=set(fs):raise ValueError('response inventory drift')
            for name,detail in fs.items():
                f=source/name
                if sha(f)!=detail['sha256'] or f.stat().st_size!=detail['bytes']:raise ValueError('lock mismatch: '+arm+'/'+name)
                shutil.copyfile(f,target/name)
            (t/'response-manifest.json').write_text(json.dumps({'source_commit':m['source_commit'],'pinned_scoring_inputs':m['pinned_scoring_inputs'],'responses':fs}))
            r=score_original(case_root,t)
        # Post-lock sensitivity: allow only the exact alternate pointer syntax,
        # count topology independently of required two-endpoint citations.
        diagnostic=Counter()
        graphs=load(case_root/'evidence/airg.json')
        for name in fs:
            code=Path(name).stem;x=load(source/name)
            cov=load(case_root/f'evidence/raw/{code}/coverage.json')
            for a in r['post_lock_negative_coverage_audit']:
                if a['condition']==code and a['actual_coverage_status']=='complete' and ('coverage.json#sources.'+a['expected_complete_source']) in a['refs']:
                    diagnostic['alternate_negative_coverage_citations']+=1
            ref={(e.get('from'),e.get('to'),e.get('status')) for e in graphs[code]['edges'] if e['status']=='confirmed'}
            pred={(e.get('from'),e.get('to'),e.get('status')) for e in x['graph']['edges'] if e['status']=='confirmed'}
            diagnostic['confirmed_topology_matches']+=len(ref & pred)
            diagnostic['confirmed_topology_issued']+=len(pred)
            diagnostic['confirmed_topology_reference']+=len(ref)
        diagnostic['normalized_expected_negative_coverage_cited']=r['counts'].get('direct_negative_expected_coverage_cited',0)+diagnostic['alternate_negative_coverage_citations']
        arms[arm]={'post_lock_format_diagnostic':dict(diagnostic),'counts':r['counts'],'metrics':r['metrics'],'truth_matrix':r['truth_matrix'],'claim_disagreements':r['claim_disagreements'],'negative_coverage_audit':r['post_lock_negative_coverage_audit'],'conditions':{k:{'counts':v['counts'],'graph_disagreements':v['graph_disagreements']} for k,v in r['cases'].items()}}
    totals={}
    for group in ('guided','minimal'):
        c=Counter()
        for arm,v in arms.items():
            if arm.endswith('-'+group):c.update(v['counts'])
        totals[group]=dict(c)
    return {'source_commit':m['source_commit'],'arms':arms,'arm_totals_descriptive_only':totals,'limitations':'One shared analyst context per arm/model, sequential case order; not 60 independent analysts; three OpenAI model assignments, not cross-vendor, no serving snapshot/temperature confirmation. Minimal arm retains necessary definitions and differs in explicit method. Original key unadjudicated; graph metric is strict canonical match, not independent correctness.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--case-root',type=Path,default=HERE.parents[1]);p.add_argument('--output',type=Path);a=p.parse_args()
    v=json.dumps(run(a.case_root,HERE),indent=2,sort_keys=True)+'\n'
    if a.output:a.output.write_text(v,encoding='utf-8')
    else:print(v,end='')
