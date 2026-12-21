"""Integrity and deterministic rescoring gate for the locked AI-only pilot."""
import json, subprocess, sys, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EVAL=ROOT/'evaluations/ai-only-2026-12-20'

class LockedEvaluationTests(unittest.TestCase):
    def test_locked_evaluation_matches_committed_scores(self):
        actual=subprocess.check_output([sys.executable,str(EVAL/'score_evaluation.py')])
        self.assertEqual(json.loads(actual),json.loads((EVAL/'scores.json').read_bytes()))
    def test_evaluation_counts_preserve_disagreement(self):
        scores=json.loads((EVAL/'scores.json').read_bytes())
        self.assertEqual(scores['counts']['decisions'],110)
        self.assertEqual(scores['metrics']['status_accuracy']['numerator'],109)
        self.assertEqual(scores['metrics']['strict_unsupported_positive_rate']['numerator'],0)
        self.assertEqual(len(scores['claim_disagreements']),1)
        self.assertEqual(scores['claim_disagreements'][0]['condition'],'B10')
        self.assertEqual(scores['claim_disagreements'][0]['claim'],'draft_to_delivery_link')
