import unittest
from pathlib import Path
from credit import load,snapshot,project

ROOT=Path(__file__).parent
class Tests(unittest.TestCase):
    def setUp(self):
        self.data=load(ROOT/"data"/"credit_inputs.csv"); self.scenarios=load(ROOT/"data"/"scenarios.csv")
        self.r,self.e=self.data
    def test_leverage(self): self.assertAlmostEqual(snapshot(self.r)["gross_leverage"],1491.5/3747.6)
    def test_finance_coverage(self): self.assertAlmostEqual(snapshot(self.e)["ebit_finance_coverage"],67/132)
    def test_cash_service(self): self.assertAlmostEqual(snapshot(self.r)["cash_to_year1_service"],3577/1257.4)
    def test_reported_maturity_total(self):
        self.assertAlmostEqual(snapshot(self.r)["contractual_service_total"],1542)
        self.assertAlmostEqual(snapshot(self.e)["contractual_service_total"],3138)
    def test_rows(self): self.assertEqual(len(project(self.r,self.scenarios)),15)
    def test_cash_reconciliation(self):
        rs=[x for x in project(self.r,self.scenarios) if x["scenario"]=="Base"]
        self.assertAlmostEqual(rs[0]["closing_cash_proxy"],3577*.9+rs[0]["cfads"]-1257.4)
        self.assertAlmostEqual(rs[1]["closing_cash_proxy"],rs[0]["closing_cash_proxy"]+rs[1]["cfads"]-46.6)
    def test_shock_order(self):
        rows={r["scenario"]:r for r in project(self.e,self.scenarios) if r["year"]==1}
        self.assertGreater(rows["Base"]["ebitda"],rows["Adverse"]["ebitda"])
        self.assertGreater(rows["Adverse"]["ebitda"],rows["Severe"]["ebitda"])
    def test_funding_gap(self):
        for r in project(self.e,self.scenarios): self.assertEqual(r["funding_gap"],max(0,-r["closing_cash_proxy"]))
    def test_missing_year(self):
        with self.assertRaises(ValueError): project(self.e,self.scenarios[:-1])
    def test_invalid_haircut(self):
        with self.assertRaises(ValueError): project(self.e,self.scenarios,haircut=1)
    def test_negative_service(self):
        bad=dict(self.r); bad["ds_y1"]=-1
        with self.assertRaises(ValueError): project(bad,self.scenarios)
if __name__=="__main__": unittest.main()
