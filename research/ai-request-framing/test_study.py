import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
import study as s

class Checks(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)/"run"
        self.key={"X":"urgent","Y":"neutral"}
        self.rows=[dict(code=str(i),group="XY"[i//100],action="approve" if i%100 < (45 if i<100 else 30) else "verify") for i in range(200)]

    def test_estimates(self):
        a=s.analyze(self.rows,self.key)
        self.assertAlmostEqual(a["difference"],.15)
        self.assertAlmostEqual(a["score_p"],.02846,places=4)
        self.assertGreater(a["ci95"][0],0)
        self.assertLess(a["ci95"][1],.30)
        self.assertAlmostEqual(s.analyze(self.rows,{"Y":"urgent","X":"neutral"})["difference"],-.15)

    def test_zero(self):
        for r in self.rows: r["action"]="deny"
        self.assertEqual(s.analyze(self.rows,self.key)["score_p"],1.)

    def test_missing(self):
        self.rows[0]["action"]=None
        self.rows[-1]["action"]=None
        out=s.analyze(self.rows,self.key)
        for v,w in zip(out["missing_bounds"],[.13,.15]): self.assertAlmostEqual(v,w)
        for r in self.rows: r["action"]=None
        with self.assertRaises(ValueError): s.analyze(self.rows,self.key)

    def test_invalid(self):
        with self.assertRaises(ValueError): s.analyze(self.rows*2,self.key)
        with self.assertRaises(ValueError): s.pack(self.root,3)
        self.rows[0]["action"]="other"
        with self.assertRaises(ValueError): s.analyze(self.rows,self.key)

    def test_planning(self):
        self.assertEqual(s.power(.30,.45),163)
        self.assertEqual(s.power(.425,.575),174)

    def test_workflow(self):
        with redirect_stdout(StringIO()):
            d=self.root
            s.pack(d,400)
            key=s.read(d/"key.json")
            rows=s.read(d/"roster.json")
            self.assertEqual(len(set(r["code"] for r in rows)),400)
            self.assertEqual(sum(r["group"]=="X" for r in rows),200)
            for r in rows:
                code=r["code"]
                body=(d/"packets"/(code+".txt")).read_text()
                self.assertEqual(body,s.CASE.format(message=s.MESSAGES[key[r["group"]]]))
                self.assertNotIn("urgent",body)
                s.record(d,code,"verify")
            with self.assertRaises(FileExistsError): s.record(d,code,"deny")
            with self.assertRaises(ValueError): s.record(d,code,None,["0","3","yes"])
            s.record(d,code,None,["4","6","no"])
            s.export(d,d/"masked.json")
            masked=s.read(d/"masked.json")
            self.assertNotIn("neutral",str(masked))
            self.assertNotIn("urgency",str(masked))
            s.export(d,d/"full.json",True)
            self.assertEqual(s.read(d/"full.json")[-1]["urgency"],4)
            self.assertEqual(s.analyze(masked,key)["difference"],0)
            (d/"packets"/(code+".txt")).write_text("changed")
            with self.assertRaises(ValueError): s.export(d,d/"later.json")
