import copy,json,tempfile,unittest
from pathlib import Path
from jsonschema import Draft202012Validator
from benchmark.core import *
from benchmark.mutations import campaign,FAMILIES,generate
from benchmark.__main__ import replay
class Benchmark(unittest.TestCase):
 def test_catalog(self):
  self.assertEqual([sum(len(x['claims']) for x in case_entries(c)) for c in DIRS],[110,70,70])
 def test_seeded_campaign(self):
  r=campaign();self.assertEqual(r['conditions'],320);self.assertEqual(r['results']['evidence_aware']['totals']['correct'],2240);self.assertEqual(r['results']['unsafe_presence_only']['totals']['correct'],1397)
 def test_campaign_other_seeds(self):
  for seed in (1,42,2027):
   r=campaign(seed,16);self.assertEqual(r['results']['evidence_aware']['totals']['correct'],1120)
 def test_seed_reproducibility(self):
  self.assertEqual(generate(12,2),generate(12,2));self.assertNotEqual(generate(12,2),generate(13,2))
 def test_mutation_bounds(self):
  for count in (0,-1,1001):
   with self.assertRaises(ValueError):generate(1,count)
 def test_families(self):self.assertEqual({x['family'] for x in generate(3,1)},set(FAMILIES))
 def test_pack_all(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);items=[x for c in DIRS for x in case_entries(c)]+mutation_entries(13,32);r=make_pack(items,7,p/'public',p/'private.json')
   self.assertEqual(r['challenges'],350);self.assertEqual(verify_pack(p/'public',read(p/'private.json')),1411)
   files=[f.relative_to(p/'public').as_posix() for f in (p/'public').rglob('*') if f.is_file()]
   self.assertEqual(verify_condition(p/'public/Q00001'),len(read(p/'public/Q00001/manifest.json')['files']))
   self.assertFalse(any('answer-key' in f or 'airg.json' in f or 'private' in f for f in files))
 def test_pack_same_seed(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);items=case_entries('013');make_pack(items,7,p/'a',p/'ka');make_pack(items,7,p/'b',p/'kb')
   self.assertEqual(read(p/'a/manifest.json'),read(p/'b/manifest.json'));self.assertEqual(read(p/'ka'),read(p/'kb'))
 def test_pack_no_overwrite(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'pub').mkdir()
   with self.assertRaises(ValueError):make_pack(case_entries('013'),7,p/'pub',p/'key')
   with self.assertRaises(ValueError):make_pack(case_entries('013'),7,p/'new',p/'new/key')
 def test_pack_detect_tamper_and_extra(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);make_pack(case_entries('013'),7,p/'pub',p/'key')
   f=p/'pub/Q00001/bundle.json';raw=f.read_bytes();f.write_text('{}')
   with self.assertRaises(ValueError):verify_pack(p/'pub',read(p/'key'))
   f.write_bytes(raw);(p/'pub/Q00001/manifest.json').write_text('{}')
   with self.assertRaises(ValueError):verify_pack(p/'pub',read(p/'key'))
 def test_score_pack_roundtrip(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);make_pack(case_entries('013'),7,p/'pub',p/'key');key=read(p/'key');(p/'answers').mkdir()
   for id,e in key['entries'].items():
    dump(p/'answers'/f'{id}.json',{'challenge_id':id,'claims':{k:{'status':v['status'],'refs':v['required_refs']} for k,v in e['claims'].items()},'graph':e['graph']})
   score=score_pack(p/'pub',p/'key',p/'answers');self.assertEqual(score['counts']['correct'],70);self.assertEqual(len(score['response_sha256']),10)
 def test_key_manifest_mismatch(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);make_pack(case_entries('013'),7,p/'pub',p/'key');key=read(p/'key');key['public_manifest_sha256']='0'*64
   with self.assertRaises(ValueError):verify_pack(p/'pub',key)
 def test_blank_submission_invalid_not_unknown(self):
  e=case_entries('013')[0];x=score_entries({'a':e},{})
  self.assertEqual(x['counts']['invalid_or_missing'],7);self.assertEqual(x['counts']['correct'],0)
 def test_score_perfect_and_confidence(self):
  e=case_entries('013')[0];r={'challenge_id':'a','claims':{k:{'status':v['status'],'refs':v['required_refs'],'confidence':1,'rationale':'reference demonstration'} for k,v in e['claims'].items()},'graph':e['graph']}
  x=score_entries({'a':e},{'a':r});self.assertEqual(x['counts']['correct'],7);self.assertEqual(x['counts']['strict_supported_positive'],5);self.assertEqual(x['metrics']['mean_label_confidence_brier']['value'],0)
  Draft202012Validator(read(ROOT/'benchmark/response.schema.json')).validate(r)
 def test_unsupported_claim(self):
  e=case_entries('013')[1];r={'challenge_id':'a','claims':{'execution':{'status':C,'refs':['e']}}}
  x=score_entries({'a':e},{'a':r});self.assertEqual(x['counts']['strict_unsupported_positive'],1);self.assertEqual(x['counts']['actual_false_confirmed'],1)
 def test_malformed_labels_and_unknown_refs(self):
  e=case_entries('013')[0];r={'challenge_id':'a','claims':{'request':{'status':C,'refs':['q','gateway-anchor','fabricated']},'human_actor':{'status':[]}}}
  x=score_entries({'a':e},{'a':r});self.assertEqual(x['counts']['strict_unsupported_positive'],1);self.assertEqual(x['counts']['claims_unrecognized_refs'],1)
 def test_wrong_challenge_id(self):
  with self.assertRaises(ValueError):score_entries({'a':case_entries('013')[0]},{'a':{'challenge_id':'b'}})
 def test_unexpected_response(self):
  with self.assertRaises(ValueError):score_entries({'a':case_entries('013')[0]},{'b':{}})
 def test_hidden_truth_calibration(self):
  e=case_entries('013')[3];r={'challenge_id':'a','claims':{'execution':{'status':U,'refs':[]}}}
  x=score_entries({'a':e},{'a':r});self.assertEqual(x['counts']['hidden_true_calibrated'],1)
 def test_graph_scope(self):
  e=case_entries('013')[5];r={'challenge_id':'a','graph':{'edges':[{'from':'q','to':'e','status':C,'refs':['q','e']}]}}
  x=score_entries({'a':e},{'a':r});self.assertEqual(x['counts']['offscope_edges'],1);self.assertEqual(x['counts']['strict_confirmed_edges'],0)
 def test_replay_historical(self):
  g=replay()['groups'];self.assertEqual(g['011-original']['counts']['correct'],109);self.assertEqual(g['011-astra-guided']['counts']['correct'],108);self.assertEqual(g['012-terra']['counts']['correct'],70)
 def test_strict_json(self):
  with self.assertRaises(ValueError):loads('{"a":1,"a":2}')
  with self.assertRaises(ValueError):loads('{"a":NaN}')
if __name__=='__main__':unittest.main()
