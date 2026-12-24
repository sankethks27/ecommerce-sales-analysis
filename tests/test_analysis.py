import json,sqlite3,unittest
from pathlib import Path
import pandas as pd
from src.analysis import ROOT, prepare, pandas_kpis, cross_check, sql_tables, verify_archive

class EcommerceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db=ROOT/"data/processed/retail.sqlite"
        cls.df=pd.read_csv(ROOT/"data/processed/transactions.csv",dtype={
            "invoice_no":"string","stock_code":"string","customer_id":"string","country":"string","description":"string"})
        cls.tables=sql_tables(cls.db,ROOT)
    def test_source_checksum(self):
        p,m=verify_archive(ROOT); self.assertEqual(m["original_rows"],541909)
        self.assertTrue(p.exists())
    def test_original_rows_and_keys(self):
        self.assertEqual(len(self.df),541909)
        self.assertTrue(self.df.line_id.is_unique)
        with sqlite3.connect(self.db) as con:
            self.assertEqual(con.execute("PRAGMA integrity_check").fetchone()[0],"ok")
            self.assertEqual(con.execute("SELECT COUNT(*) FROM transactions").fetchone()[0],541909)
    def test_missing_ids_not_imputed(self):
        self.assertGreater(self.df.customer_id.isna().sum(),0)
        self.assertGreater(self.df.description.isna().sum(),0)
    def test_classification_fixture(self):
        raw=pd.DataFrame({"InvoiceNo":["100","C100","101","C102","103","104","100"],"StockCode":["A"]*7,
            "Description":["item"]*7,"Quantity":[2,-1,-1,2,4,0,2],"InvoiceDate":pd.to_datetime(["2011-01-01"]*7),
            "UnitPrice":[1.2345,1.2345,2.,2.,0.,3.,1.2345],"CustomerID":[1,1,None,1,1,1,1],"Country":["UK"]*7})
        d=prepare(raw)
        self.assertEqual(d.line_class.tolist(),["purchase","cancellation","other_adjustment","other_adjustment",
                                                "excluded_nonpositive_price_or_zero_qty","excluded_nonpositive_price_or_zero_qty","purchase"])
        self.assertEqual(d.line_value_1e4.iloc[0],24690)
        self.assertEqual(d.exact_duplicate_after_first.sum(),1)
        self.assertTrue(pd.isna(d.customer_id.iloc[2]))
    def test_sql_pandas_exact_money(self):
        k=cross_check(self.df,self.tables)
        self.assertEqual(k["gross_purchase_1e4"]-k["cancellation_value_1e4"]+k["other_adjustment_1e4"],k["signed_value_1e4"])
    def test_class_count_sum(self):
        self.assertEqual(self.tables["line_quality"].lines.sum(),len(self.df))
    def test_invoice_denominator(self):
        p=self.df[self.df.line_class.eq("purchase")]
        self.assertLess(p.invoice_no.nunique(),len(p))
        self.assertEqual(self.tables["invoice_value_bands"].purchase_invoices.sum(),p.invoice_no.nunique())
    def test_purchase_eligibility(self):
        p=self.df[self.df.line_class.eq("purchase")]
        self.assertTrue(p.quantity.gt(0).all())
        self.assertTrue(p.unit_price_1e4.gt(0).all())
        self.assertFalse(p.invoice_no.str.upper().str.startswith("C").any())
    def test_report_artifacts(self):
        self.assertEqual(len(list((ROOT/"reports/figures").glob("*.png"))),8)
        metrics=json.loads((ROOT/"reports/metrics.json").read_text())
        self.assertTrue(metrics["last_date"].startswith("2011-12-09"))
        self.assertEqual(len(self.tables),8)
if __name__=="__main__":
    unittest.main()
