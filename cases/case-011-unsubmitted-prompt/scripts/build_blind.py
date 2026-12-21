"""Create neutral evidence-only packs without facilitator interpretations."""
import argparse, shutil, json
from pathlib import Path
from lab import ROOT,DESIGNS,CLAIMS,manifest,dump,verify_manifest
VERIFY='''from pathlib import Path
import hashlib,json
p=Path(__file__).resolve().parent
m=json.loads((p/'manifest.json').read_text())
seen=set()
for a in m['artifacts']:
    rel=a['path']; f=(p/rel).resolve()
    if rel in seen or p not in f.parents or not f.is_file() or f.stat().st_size!=a['bytes'] or hashlib.sha256(f.read_bytes()).hexdigest()!=a['sha256']: raise SystemExit('FAIL: '+rel)
    seen.add(rel)
if seen!={f.relative_to(p).as_posix() for f in (p/'evidence').rglob('*') if f.is_file()}: raise SystemExit('FAIL: coverage mismatch')
print('Verified',len(seen),'artifacts; package integrity only.')
'''
def build(out):
    out.mkdir(parents=True,exist_ok=True)
    (out/'START-HERE.md').write_text('# Case 011 evidence-only exercise\nDistribute one condition folder per exercise. These are entirely synthetic decoded records, not actual Claude artifacts. Do not inspect the full research package before locking responses. Neutral IDs do not encode outcomes. No answer key is included. Record scope and cite evidence for each conclusion.\n')
    for code in DESIGNS:
        p=out/code; ev=p/'evidence';ev.mkdir(parents=True,exist_ok=True)
        for f in (ROOT/'evidence/raw'/code).iterdir():shutil.copyfile(f,ev/f.name)
        dump(p/'manifest.json',manifest(p,list(ev.iterdir()),['normalized events','author AIRG','ground truth','generator','findings','other condition folders (when distributed individually)']))
        (p/'verify.py').write_text(VERIFY)
        (p/'instructions.md').write_text((ROOT/'analyst-guide.md').read_text().replace('Use the separate evidence-only ZIP, not this archive, for the initial exercise. ','')+'\nThe raw records are simulated logical-source exports. `coverage.json` is a modeled collection assertion. `complete` permits only scoped non-observation. `gap` means absence is not diagnostic. Coverage counts include all records in the acquired export, including off-scope records; filter by scope before conclusions. Timestamps UTC; record IDs are not chronological proof of causality.\n')
        dump(p/'response.json',{'condition':code,'reviewer_id':'','role':'','experience':'','assistance_and_model_version':'','start_utc':'','end_utc':'','prior_familiarity':'','claims':{k:{'status':'','refs':[],'rationale':''} for k in CLAIMS},'graph':{'nodes':[],'edges':[]},'alternative_explanations':[],'missing_sources':[],'escalation_decision':'','containment_and_recovery':''})
        verify_manifest(p,json.loads((p/'manifest.json').read_text()))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);build(p.parse_args().output)

# The source distribution can be packaged deterministically for GitHub downloads.
def archive_bytes(folder):
    import io, zipfile
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for f in sorted(folder.rglob('*')):
            if f.is_file():
                info=zipfile.ZipInfo(f.relative_to(folder).as_posix(),date_time=(2000,1,1,0,0,0))
                info.create_system=3;info.external_attr=0o100644<<16;info.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(info,f.read_bytes(),compresslevel=9)
    return stream.getvalue()
