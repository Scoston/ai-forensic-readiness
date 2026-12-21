import unittest,sys,tempfile,json,zipfile,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'));sys.path.insert(0,str(ROOT/'evaluations'))
from score import score
from package_blind import package
class Evaluations(unittest.TestCase):
 def test_locked_scores(self):
  self.assertEqual(score(),json.loads((ROOT/'evaluations/scores.json').read_text()))
 def test_blind_package(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.zip';q=Path(d)/'b.zip';package(p);package(q)
   self.assertEqual(p.read_bytes(),q.read_bytes())
   with zipfile.ZipFile(p) as z:
    self.assertEqual(len(z.namelist()),31)
    self.assertEqual(z.read('instructions.md'),(ROOT/'analyst-guide.md').read_bytes())
    for i in range(1,11):
     c=f'C{i:02}';b=z.read(c+'/bundle.json');m=json.loads(z.read(c+'/manifest.json'))
     self.assertEqual(hashlib.sha256(b).hexdigest(),m['sha256']);self.assertEqual(len(b),m['bytes'])
     self.assertEqual(b,(ROOT/'evidence'/f'{c}.json').read_bytes())
     self.assertTrue(all(a['status']=='' for a in json.loads(z.read(c+'/response.json'))['claims'].values()))
if __name__=='__main__':unittest.main()
