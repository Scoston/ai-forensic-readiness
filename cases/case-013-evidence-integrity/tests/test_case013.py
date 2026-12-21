import unittest,sys,tempfile,copy,json,zipfile,hashlib
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from lab import *
from package_blind import package
class Integrity(unittest.TestCase):
 def test_all_conditions(self):
  for code in REF:
   with self.subTest(code=code):self.assertEqual(infer(fixture(code))['claims'],{k:v['status'] for k,v in ref_for(code).items()})
 def test_schema(self):
  schema=load(ROOT/'schemas/case-013-bundle.schema.json');Draft202012Validator.check_schema(schema);v=Draft202012Validator(schema)
  for code in REF:v.validate(fixture(code))
 def test_wrong_source_kind(self):
  b=fixture('D01');b['records'][0]['kind']='executed';v=Draft202012Validator(load(ROOT/'schemas/case-013-bundle.schema.json'));self.assertFalse(v.is_valid(b))
 def test_manifest_actual(self):self.assertEqual(verify(ROOT),11)
 def test_manifest_tamper(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);build(p);(p/'evidence/D01.json').write_text('{}')
   with self.assertRaises(ValueError):verify(p)
 def test_manifest_extra(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);build(p);(p/'evidence/extra.json').write_text('{}')
   with self.assertRaises(ValueError):verify(p)
 def test_outer_integrity_not_authenticity(self):
  verify(ROOT);d=infer(load(ROOT/'evidence/D02.json'))['claims'];self.assertEqual((d['source_export_intact'],d['integrity_anomaly'],d['execution']),(X,C,U))
 def test_altered_row(self):
  d=infer(fixture('D03'))['claims'];self.assertEqual((d['request'],d['execution'],d['delivery'],d['request_execution_link']),(U,C,C,U))
 def test_deleted_row(self):
  d=infer(fixture('D04'))['claims'];self.assertEqual((d['execution'],d['delivery']),(U,C))
 def test_replay_does_not_duplicate_action(self):
  b=fixture('D05');d=infer(b);self.assertEqual(d['source_assessment']['executor']['verified_count'],1);self.assertEqual(d['claims']['integrity_anomaly'],C)
 def test_scope_collision(self):self.assertEqual(infer(fixture('D06'))['graph']['nodes'],[])
 def test_unverified_anchor(self):self.assertEqual(infer(fixture('D07'))['claims']['execution'],U)
 def test_missing_anchor(self):self.assertEqual(infer(fixture('D08'))['claims']['execution'],U)
 def test_conflicting_anchors(self):self.assertEqual(infer(fixture('D09'))['claims']['execution'],X)
 def test_authenticated_wrong_parent(self):
  d=infer(fixture('D10'))['claims'];self.assertEqual((d['source_export_intact'],d['execution'],d['request_execution_link']),(C,C,U))
 def test_wrong_anchor_scope(self):
  b=fixture('D01');b['checkpoints'][1]['scope']['tenant']='other';self.assertEqual(infer(b)['claims']['execution'],U)
 def test_wrong_anchor_epoch(self):
  b=fixture('D01');b['checkpoints'][1]['epoch']='stale';self.assertEqual(infer(b)['claims']['execution'],U)
 def test_checkpoint_conflict_one_record_id(self):
  b=fixture('D01');b['checkpoints'][1]['entries'].append({'record_id':'e','sha256':'0'*64});self.assertEqual(infer(b)['claims']['execution'],X)
 def test_blind_archive(self):
  with tempfile.TemporaryDirectory() as d:
   a=Path(d)/'a.zip';b=Path(d)/'b.zip';package(a);package(b);self.assertEqual(a.read_bytes(),b.read_bytes())
   with zipfile.ZipFile(a) as z:
    self.assertEqual(len(z.namelist()),31)
    for code in REF:
     data=z.read(code+'/bundle.json');m=json.loads(z.read(code+'/manifest.json'));self.assertEqual(hashlib.sha256(data).hexdigest(),m['sha256']);self.assertEqual(len(data),m['bytes'])
     self.assertEqual(data,(ROOT/'evidence'/f'{code}.json').read_bytes())
     self.assertTrue(all(not v['status'] for v in json.loads(z.read(code+'/response.json'))['claims'].values()))
 def test_strict_parser(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'x.json';p.write_text('{"x":1,"x":2}')
   with self.assertRaises(ValueError):load(p)
if __name__=='__main__':unittest.main()
