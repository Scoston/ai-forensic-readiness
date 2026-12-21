import unittest,sys,json,tempfile,shutil,copy
from pathlib import Path
from jsonschema import Draft202012Validator,FormatChecker
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
from lab import fixture,infer,oracle,verify,build,REFERENCE,valid_coverage,load,CLAIMS,C,N,U,X
from compare import compare
class Case012(unittest.TestCase):
 def test_oracle(self):
  for code in REFERENCE:
   with self.subTest(code=code):self.assertEqual(infer(fixture(code))['claims'],{k:v['status'] for k,v in oracle(code).items()})
 def test_schema(self):
  schema=load(ROOT/'schemas/case-012-bundle.schema.json');Draft202012Validator.check_schema(schema)
  v=Draft202012Validator(schema,format_checker=FormatChecker())
  for code in REFERENCE:v.validate(fixture(code))
 def test_claim_schema(self):
  v=Draft202012Validator(load(ROOT/'schemas/claim-assessment.schema.json'))
  example={'claim_id':'execution','scope':fixture('C01')['scope'],'status':X,'evidence_refs':['e','x'],'coverage_refs':[],'reason':'conflicting terminal observations','limitations':[]}
  v.validate(example);example['evidence_refs']=['e'];self.assertFalse(v.is_valid(example))
  example.update(status=N,evidence_refs=[]);self.assertFalse(v.is_valid(example))
  example['coverage_refs']=['cov:executor'];v.validate(example)
 def test_wrong_source_schema(self):
  b=fixture('C05');b['records'][0]['source']='executor'
  self.assertFalse(Draft202012Validator(load(ROOT/'schemas/case-012-bundle.schema.json')).is_valid(b))
 def test_manifest(self):self.assertEqual(verify(ROOT),11)
 def test_manifest_tamper(self):
  with tempfile.TemporaryDirectory() as tmp:
   t=Path(tmp);build(t);(t/'evidence/C01.json').write_text('{}')
   with self.assertRaises(ValueError):verify(t)
 def test_manifest_extra(self):
  with tempfile.TemporaryDirectory() as tmp:
   t=Path(tmp);build(t);(t/'evidence/extra.json').write_text('{}')
   with self.assertRaises(ValueError):verify(t)
 def test_gap_preserves_downstream(self):
  d=infer(fixture('C02'))['claims'];self.assertEqual((d['request'],d['execution'],d['delivery'],d['request_execution_link']),(U,C,C,U))
 def test_executor_gap(self):self.assertEqual(infer(fixture('C03'))['claims']['execution'],U)
 def test_conflict_not_majority(self):
  b=fixture('C04');self.assertEqual(infer(b)['claims']['execution'],X)
  b['records'].append({**b['records'][2],'record_id':'copy','sequence':3})
  self.assertEqual(infer(b)['claims']['execution'],X)
 def test_clock_not_cause(self):
  r=infer(fixture('C05'))['claims'];self.assertEqual((r['request_before_execution'],r['request_execution_link']),(U,C))
 def test_scope_collision(self):self.assertEqual(infer(fixture('C06'))['unique_events'],0)
 def test_replay(self):
  r=infer(fixture('C07'));self.assertEqual((r['raw_scoped_records'],r['unique_events']),(6,4))
  self.assertEqual(r['claims']['execution'],C)
 def test_conflicting_replay_identity(self):
  b=fixture('C07');b['records'][4]['source_time']='2026-12-20T15:00:27Z'
  self.assertEqual(infer(b)['claims']['execution'],X)
 def test_note_not_proof(self):
  r=infer(fixture('C08'));self.assertEqual(r['unique_events'],0);self.assertEqual(r['claims']['delivery'],N)
 def test_coverage_assertion_overridden(self):
  b=fixture('C09');self.assertEqual(b['coverage']['gateway']['asserted_status'],'complete');self.assertFalse(valid_coverage(b,'gateway'));self.assertEqual(infer(b)['claims']['request'],U)
 def test_coverage_scope_mismatch(self):
  b=fixture('C01');b['coverage']['gateway']['scope']['tenant']='other'
  self.assertEqual(infer(b)['claims']['request'],U)
 def test_redacted_parent(self):
  r=infer(fixture('C10'))['claims'];self.assertEqual((r['request_execution_link'],r['execution'],r['request_before_execution']),(U,C,C))
 def test_no_human_identity(self):
  self.assertTrue(all(infer(fixture(c))['claims']['human_actor']==U for c in REFERENCE))
 def test_negative_control(self):
  r=compare();self.assertEqual(r['evidence_aware']['counts']['correct'],70)
  self.assertGreater(r['unsafe_presence_only']['counts']['unsupported_confirmations'],0)
  self.assertGreater(r['unsafe_presence_only']['counts']['incorrect_negatives'],0)
if __name__=='__main__':unittest.main()
