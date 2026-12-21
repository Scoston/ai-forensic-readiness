"""CLI: catalog, pack, verify, score, mutate, replay. Standard-library only."""
import argparse,json,sys
from pathlib import Path
from .core import ROOT,case_entries,mutation_entries,make_pack,verify_pack,verify_condition,score_pack,score_entries,read,sha
from .mutations import campaign
def output(value,p=None):
    v=json.dumps(value,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n'
    if p:
        with Path(p).open('x',encoding='utf-8') as f:f.write(v)
    else:print(v,end='')
def replay(root=ROOT):
    report={};groups={}
    c11=root/'cases/case-011-unsubmitted-prompt/evaluations'
    groups['011-original']=('011',c11/'ai-only-2026-12-20/locked-responses')
    for p in sorted((c11/'multi-model-2026-12-20/locked').iterdir()):
        if p.is_dir():groups['011-'+p.name]=('011',p)
    for case,dirname in [('012','case-012-missing-evidence'),('013','case-013-evidence-integrity')]:
        locks=root/'cases'/dirname/'evaluations/locked'
        if locks.exists():
            for p in sorted(locks.iterdir()):
                if p.is_dir():groups[case+'-'+p.name]=(case,p)
    for group,(case,folder) in groups.items():
        e={x['condition']:x for x in case_entries(case,root)};responses={p.stem:read(p) for p in sorted(folder.glob('*.json'))}
        if set(responses)!=set(e):raise ValueError('incomplete locked group: '+group)
        result=score_entries(e,responses)
        report[group]={'counts':result['counts'],'metrics':result['metrics'],'response_sha256':{p.name:sha(p) for p in sorted(folder.glob('*.json'))}}
    return {'groups':report,'limitations':'Re-scored earlier locked files under unified metrics (not new AI calls). Claim agreement comparable; ref/graph metrics can differ from historical strict scorers due explicit aliases and negative ref rules. Contexts/arms not independent; do not pool as population accuracy.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('catalog');q=sub.add_parser('pack');q.add_argument('--cases',nargs='+',choices=['011','012','013','mutations'],default=['011','012','013']);q.add_argument('--seed',type=int,default=1301);q.add_argument('--per-family',type=int,default=32);q.add_argument('--public',type=Path,required=True);q.add_argument('--private',type=Path,required=True)
    q=sub.add_parser('verify');v=q.add_mutually_exclusive_group(required=True);v.add_argument('--public',type=Path);v.add_argument('--condition',type=Path);q.add_argument('--private',type=Path)
    q=sub.add_parser('score');q.add_argument('--public',type=Path,required=True);q.add_argument('--private',type=Path,required=True);q.add_argument('--responses',type=Path,required=True);q.add_argument('--output',type=Path)
    q=sub.add_parser('mutate');q.add_argument('--seed',type=int,default=1301);q.add_argument('--per-family',type=int,default=32);q.add_argument('--output',type=Path)
    q=sub.add_parser('replay');q.add_argument('--output',type=Path)
    a=p.parse_args()
    if a.cmd=='catalog':output({'cases':{c:{'conditions':len(case_entries(c)),'claims':sum(len(x['claims']) for x in case_entries(c))} for c in ['011','012','013']},'mutation_families':10})
    elif a.cmd=='pack':
        if len(set(a.cases))!=len(a.cases):raise ValueError('duplicate selection')
        es=[]
        for c in a.cases:es.extend(mutation_entries(a.seed,a.per_family) if c=='mutations' else case_entries(c))
        output(make_pack(es,a.seed,a.public,a.private))
    elif a.cmd=='verify':
        if a.condition and a.private:raise ValueError('private key not for analyst condition verification')
        output({'verified_files':verify_condition(a.condition) if a.condition else verify_pack(a.public,read(a.private) if a.private else None)})
    elif a.cmd=='score':output(score_pack(a.public,a.private,a.responses),a.output)
    elif a.cmd=='mutate':output(campaign(a.seed,a.per_family),a.output)
    elif a.cmd=='replay':output(replay(),a.output)
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,KeyError,TypeError) as e:print('ERROR:',e,file=sys.stderr);sys.exit(1)
