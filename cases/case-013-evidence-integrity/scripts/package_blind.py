"""Deterministic neutral exercise ZIP; no source, key, graph or findings."""
from pathlib import Path
import argparse,hashlib,json,zipfile
from lab import ROOT,CLAIMS,REF,verify
def package(output):
    verify(ROOT)
    def write(z,name,data):
        info=zipfile.ZipInfo(name,(2026,12,20,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,data)
    with zipfile.ZipFile(output,'x') as z:
        write(z,'instructions.md',(ROOT/'analyst-guide.md').read_bytes())
        for code in REF:
            b=(ROOT/'evidence'/f'{code}.json').read_bytes()
            write(z,code+'/bundle.json',b)
            write(z,code+'/manifest.json',json.dumps({'path':'bundle.json','bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()},indent=2)+'\n')
            write(z,code+'/response.json',json.dumps({'condition':code,'claims':{c:{'status':'','refs':[],'rationale':''} for c in CLAIMS},'graph':{'nodes':[],'edges':[]},'alternative_explanations':[],'missing_sources':[],'escalation':'','assigned_model':'','role':'AI-only','start_utc':'','end_utc':''},indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();package(a.output)
