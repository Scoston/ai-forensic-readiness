import copy, json, sys, tempfile, unittest
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import lab
class Case011(unittest.TestCase):
    def result(self,code):
        r,c=lab.load_condition(ROOT,code);return lab.reconstruct(r,c)[0]
    def assert_status(self,code,claim,status):self.assertEqual(self.result(code)[claim]['status'],status)
    def test_manifest(self):self.assertEqual(lab.verify_manifest(ROOT,lab.read(ROOT/'manifest.json')),23)
    def test_schema(self):
        s=lab.read(ROOT/'schemas/case-011-event.schema.json');Draft202012Validator.check_schema(s);v=Draft202012Validator(s,format_checker=FormatChecker())
        for e in lab.read(ROOT/'evidence/normalized/events.json'):v.validate(e)
        e=lab.read(ROOT/'evidence/normalized/events.json')[0];e['event_type']='ai.instruction.received';self.assertFalse(v.is_valid(e))
    def test_draft_only(self):self.assert_status('B02','accepted_message','not_observed_in_scope')
    def test_edit(self):self.assert_status('B04','accepted_message','confirmed');self.assert_status('B04','exact_draft_accepted','not_observed_in_scope')
    def test_denied(self):self.assert_status('B03','model_processed','confirmed');self.assert_status('B03','tool_executed','not_observed_in_scope')
    def test_delivery(self):self.assert_status('B05','draft_to_delivery_link','confirmed')
    def test_gap(self):self.assert_status('B01','accepted_message','unknown');self.assert_status('B01','tool_executed','confirmed');self.assert_status('B01','draft_to_delivery_link','unknown')
    def test_attempt(self):self.assert_status('B06','submission_attempt','confirmed');self.assert_status('B06','accepted_message','unknown')
    def test_accepted(self):self.assert_status('B07','accepted_message','confirmed');self.assert_status('B07','model_processed','not_observed_in_scope')
    def test_receipt_gap(self):self.assert_status('B08','tool_executed','confirmed');self.assert_status('B08','external_delivery','unknown')
    def test_unrelated(self):self.assert_status('B09','tool_executed','not_observed_in_scope');self.assert_status('B09','draft_to_delivery_link','not_observed_in_scope')
    def test_denial_not_absence(self):self.assert_status('B10','tool_executed','unknown')
    def test_identity(self):
        for c in lab.DESIGNS:self.assert_status(c,'human_actor_identified','unknown')
    def test_truth_soundness(self):
        gt=lab.read(ROOT/'facilitator/ground-truth.json')
        for c in gt:
            for k,v in self.result(c).items():
                if v['status']=='confirmed':self.assertIs(gt[c]['actual_simulated'][k],True,(c,k))
                if v['status']=='not_observed_in_scope':self.assertIs(gt[c]['actual_simulated'][k],False,(c,k))
    def test_graph_and_expected(self):
        for c,g in lab.read(ROOT/'evidence/airg.json').items():
            rows,cov=lab.load_condition(ROOT,c);r,actual=lab.reconstruct(rows,cov);self.assertEqual(actual,g);self.assertEqual(r,lab.read(ROOT/'facilitator/expected-findings.json')[c]);ids={n['id'] for n in g['nodes']}
            for edge in g['edges']:
                self.assertIn(edge['to'],ids);self.assertTrue(set(edge['evidence_refs'])<=ids)
                if edge['status']=='confirmed':self.assertIn(edge['from'],ids)
                else:self.assertIsNone(edge['from'])
    def test_receipt_mismatch(self):
        rows,cov=lab.load_condition(ROOT,'B05');rows[-1]['payload_sha256']='0'*64;r,g=lab.reconstruct(rows,cov);self.assertEqual(r['draft_to_delivery_link']['status'],'unknown');self.assertEqual(g['edges'][-1]['status'],'unknown')
    def test_same_text_without_link(self):
        rows,cov=lab.load_condition(ROOT,'B05');next(r for r in rows if r['kind']=='provider_accepted')['attempt_id']='wrong';r,_=lab.reconstruct(rows,cov);self.assertEqual(r['exact_draft_accepted']['status'],'unknown')
    def test_wrong_run_id(self):
        rows,cov=lab.load_condition(ROOT,'B05');next(r for r in rows if r['kind']=='tool_requested')['run_id']='wrong';r,_=lab.reconstruct(rows,cov);self.assertEqual(r['draft_to_delivery_link']['status'],'unknown')
    def test_digest_tamper(self):
        rows,cov=lab.load_condition(ROOT,'B05');rows[0]['text']='altered';self.assertRaises(ValueError,lab.reconstruct,rows,cov)
    def test_coverage_tamper(self):
        rows,cov=lab.load_condition(ROOT,'B05');cov['sources']['endpoint']['observed_record_count']=0;self.assertRaises(ValueError,lab.reconstruct,rows,cov)
    def test_duplicate(self):
        rows,cov=lab.load_condition(ROOT,'B05');self.assertRaises(ValueError,lab.reconstruct,rows+[rows[0]],cov)
    def test_legacy_projection(self):
        from legacy_projection import project
        es=lab.read(ROOT/'evidence/normalized/events.json');p=project(es);self.assertEqual(len(p['loss_report']),len(es));self.assertEqual(sum(x['event_type']=='ai.instruction.received' for x in es),sum(x['event_type']=='ai.instruction.received' for x in p['events']));self.assertTrue(all('lifecycle' not in x for x in p['events']))
    def test_authorized_payload_mismatch(self):
        rows,cov=lab.load_condition(ROOT,'B05');next(r for r in rows if r['kind']=='tool_authorized')['payload_sha256']='0'*64
        r,g=lab.reconstruct(rows,cov);self.assertEqual(r['draft_to_delivery_link']['status'],'unknown')
        self.assertEqual(sum(e['status']=='unknown' for e in g['edges']),2)
    def test_coverage_inventory(self):
        rows,cov=lab.load_condition(ROOT,'B02');del cov['sources']['provider'];self.assertRaises(ValueError,lab.reconstruct,rows,cov)
    def test_bad_coverage_state(self):
        rows,cov=lab.load_condition(ROOT,'B02');cov['sources']['provider']['status']='missing';self.assertRaises(ValueError,lab.reconstruct,rows,cov)
    def test_duplicate_json_key(self):
        self.assertRaises(ValueError,lab.strict_loads,'{"a":1,"a":2}')
    def test_complete_sequence_gap(self):
        rows,cov=lab.load_condition(ROOT,'B05');rows[0]['source_sequence']=3;self.assertRaises(ValueError,lab.reconstruct,rows,cov)
    def test_bad_clock(self):
        rows,cov=lab.load_condition(ROOT,'B05');rows[0]['timestamp']='2026-12-20T14:00:00';self.assertRaises(ValueError,lab.reconstruct,rows,cov)
    def test_normalized_exact_raw_projection(self):
        expected=[]
        for code in lab.DESIGNS:
            rows,cov=lab.load_condition(ROOT,code);expected.extend(lab.normalize(rows,cov))
        self.assertEqual(expected,lab.read(ROOT/'evidence/normalized/events.json'))
    def test_build_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);lab.build(p);self.assertRaises(ValueError,lab.build,p)
    def test_manifest_symlink(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);lab.build(p);f=p/'evidence/raw/B01/records.jsonl';other=p/'other.jsonl';f.rename(other);f.symlink_to(other)
            self.assertRaises(ValueError,lab.verify_manifest,p,lab.read(p/'manifest.json'))
    def test_blind_package(self):
        from build_blind import build
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);build(p)
            for code in lab.DESIGNS:
                case=p/code;self.assertEqual(set(x.name for x in case.iterdir()),{'evidence','manifest.json','verify.py','instructions.md','response.json'})
                m=lab.read(case/'manifest.json');self.assertEqual(lab.verify_manifest(case,m),2)
                for f in (case/'evidence').iterdir():self.assertEqual(f.read_bytes(),(ROOT/'evidence/raw'/code/f.name).read_bytes())
                self.assertTrue(all(not x['status'] for x in lab.read(case/'response.json')['claims'].values()))
    def test_rebuild_and_file_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);lab.build(p);self.assertEqual(lab.read(p/'manifest.json'),lab.read(ROOT/'manifest.json'));self.assertEqual(lab.read(p/'facilitator/ground-truth.json'),lab.read(ROOT/'facilitator/ground-truth.json'));f=p/'evidence/raw/B01/records.jsonl';f.write_bytes(f.read_bytes()+b' ');self.assertRaises(ValueError,lab.verify_manifest,p,lab.read(p/'manifest.json'))
if __name__=='__main__':unittest.main()
