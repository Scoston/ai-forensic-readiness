"""Build or compare a deterministic blind reviewer ZIP."""
import argparse,tempfile
from pathlib import Path
from build_blind import build,archive_bytes
p=argparse.ArgumentParser();p.add_argument('output',type=Path);p.add_argument('--check',action='store_true');a=p.parse_args()
with tempfile.TemporaryDirectory() as d:
    root=Path(d);build(root);data=archive_bytes(root)
if a.check:
    if a.output.read_bytes()!=data:raise SystemExit('Blind package differs')
else:
    if a.output.exists():raise SystemExit('Refusing to overwrite archive')
    a.output.write_bytes(data)
print('Case 011 blind archive verified/generated:',len(data),'bytes')
