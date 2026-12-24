"""Parse original XLSX, store SQLite facts, run SQL, cross-check against Pandas."""
import hashlib
import io
import json
import sqlite3
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ROOT = Path(__file__).resolve().parents[1]
SCALE=10_000

def verify_archive(root):
    manifest=json.loads((root/"data/source_manifest.json").read_text())
    p=root/"data/original/online_retail.zip"
    if hashlib.sha256(p.read_bytes()).hexdigest()!=manifest["sha256"]:
        raise ValueError("Source archive checksum mismatch.")
    return p,manifest

def normalize_identifier(series):
    # Excel numeric IDs are integers; preserve text codes, e.g. C invoices.
    return series.astype("string").str.strip().str.replace(r"^([0-9]+)\.0$",r"\1",regex=True)

def line_classes(df):
    bad=(df.unit_price_1e4<=0)|df.quantity.eq(0)
    cancel=df.invoice_no.str.upper().str.startswith("C",na=False)
    return pd.Series(np.select([bad,cancel & df.quantity.lt(0),~cancel & df.quantity.gt(0)],
        ["excluded_nonpositive_price_or_zero_qty","cancellation","purchase"],
        default="other_adjustment"),index=df.index)

def load_raw(root=ROOT):
    root=Path(root); p,manifest=verify_archive(root)
    with ZipFile(p) as z:
        raw=pd.read_excel(io.BytesIO(z.read(manifest["source_workbook"])),engine="openpyxl")
    expected=["InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country"]
    if raw.shape!=(manifest["original_rows"],8) or list(raw.columns)!=expected:
        raise ValueError(f"Unexpected original dataset {raw.shape}, {list(raw.columns)}")
    return raw

def prepare(raw):
    required=["InvoiceNo","StockCode","Quantity","InvoiceDate","UnitPrice","Country"]
    if raw[required].isna().any().any():
        raise ValueError("Unexpected nulls in required fields")
    duplicate=raw.duplicated(keep="first").astype("int64")
    prices=pd.to_numeric(raw.UnitPrice,errors="raise")
    scaled=prices*SCALE
    if not np.allclose(scaled,np.rint(scaled),rtol=0,atol=1e-5):
        raise ValueError("Unit price exceeds supported 4-decimal precision")
    quantity=pd.to_numeric(raw.Quantity,errors="raise")
    if not np.equal(quantity,np.rint(quantity)).all(): raise ValueError("Noninteger quantity")
    df=pd.DataFrame({"line_id":np.arange(1,len(raw)+1,dtype="int64"),
        "invoice_no":normalize_identifier(raw.InvoiceNo),
        "stock_code":normalize_identifier(raw.StockCode),
        "description":raw.Description.astype("string"),
        "quantity":quantity.astype("int64"),
        "invoice_date":pd.to_datetime(raw.InvoiceDate).dt.strftime("%Y-%m-%d %H:%M:%S"),
        "unit_price_1e4":np.rint(scaled).astype("int64"),
        "customer_id":normalize_identifier(raw.CustomerID),
        "country":raw.Country.astype("string"),
        "exact_duplicate_after_first":duplicate})
    df["month"]=df.invoice_date.str[:7]
    df["line_value_1e4"]=df.quantity*df.unit_price_1e4
    df["line_class"]=line_classes(df)
    return df

def write_db(df, root):
    target=root/"data/processed/retail.sqlite"
    if target.exists(): target.unlink()
    base_cols=["line_id","invoice_no","stock_code","description","quantity","invoice_date","unit_price_1e4",
               "customer_id","country","exact_duplicate_after_first"]
    with sqlite3.connect(target) as con:
        con.executescript((root/"sql/schema.sql").read_text())
        df[base_cols].to_sql("transactions",con,if_exists="append",index=False,chunksize=10_000)
        assert con.execute("PRAGMA integrity_check").fetchone()[0]=="ok"
    return target

def sql_tables(db, root):
    result={}
    with sqlite3.connect(db) as con:
        for path in sorted((root/"sql").glob("[0-9][0-9]_*.sql")):
            name=path.stem[3:]
            result[name]=pd.read_sql_query(path.read_text(),con)
    return result

def pandas_kpis(df):
    p=df[df.line_class.eq("purchase")]
    c=df[df.line_class.eq("cancellation")]
    a=df[df.line_class.eq("other_adjustment")]
    excluded=df.line_class.eq("excluded_nonpositive_price_or_zero_qty")
    return {
      "source_lines":len(df),"purchase_lines":len(p),"purchase_invoices":p.invoice_no.nunique(),
      "identified_customers":p.customer_id.nunique(),"purchase_countries":p.country.nunique(),
      "purchase_stock_codes":p.stock_code.nunique(),"gross_purchase_1e4":p.line_value_1e4.sum(),
      "cancellation_value_1e4":-c.line_value_1e4.sum(),"other_adjustment_1e4":a.line_value_1e4.sum(),
      "signed_value_1e4":df.loc[~excluded,"line_value_1e4"].sum(),
      "unknown_customer_purchase_1e4":p.loc[p.customer_id.isna(),"line_value_1e4"].sum(),
      "gross_without_duplicate_1e4":p.loc[p.exact_duplicate_after_first.eq(0),"line_value_1e4"].sum(),
      "excluded_lines":int(excluded.sum())}

def cross_check(df,tables):
    kp=pandas_kpis(df)
    for key,value in kp.items():
        if int(value)!=int(tables["kpis"].iloc[0][key]):
            raise ValueError(f"SQL/Pandas mismatch {key}")
    p=df[df.line_class.eq("purchase")]
    for name,col in [("country_sales","country"),("product_sales","stock_code"),("monthly_sales","month")]:
        left=p.groupby(col).line_value_1e4.sum().sort_index()
        right=tables[name].set_index(col).gross_purchase_1e4.sort_index()
        right=right[right.ne(0)]
        pd.testing.assert_series_equal(left,right,check_names=False,check_dtype=False,check_index_type=False)
    assert int(tables["invoice_value_bands"].purchase_invoices.sum())==int(kp["purchase_invoices"])
    assert int(tables["invoice_value_bands"].gross_purchase_1e4.sum())==int(kp["gross_purchase_1e4"])
    assert kp["gross_purchase_1e4"]-kp["cancellation_value_1e4"]+kp["other_adjustment_1e4"]==kp["signed_value_1e4"]
    return kp

def report_tables(tables,df):
    output={}
    for name,t in tables.items():
        t=t.copy()
        for col in list(t.columns):
            if col.endswith("_1e4"):
                t[col[:-4]+"_gbp"]=t[col]/SCALE
        output[name]=t
    # Label the most common observed description per stock code without merging names.
    p=df[df.line_class.eq("purchase") & df.description.notna()]
    desc=(p.groupby(["stock_code","description"]).size().rename("n").reset_index()
          .sort_values(["stock_code","n","description"],ascending=[True,False,True])
          .drop_duplicates("stock_code").set_index("stock_code").description)
    output["product_sales"].insert(1,"representative_description",output["product_sales"].stock_code.map(desc))
    output["monthly_sales"]["partial_month"]=output["monthly_sales"].month.eq(df.invoice_date.max()[:7])
    output["weekday_sales"]["weekday"]=output["weekday_sales"].weekday_number_sunday_zero.map(
        dict(enumerate(["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"])))
    return output

def save_charts(t,figures):
    plt.rcParams.update({"font.size":10,"axes.spines.top":False,"axes.spines.right":False,"axes.titleweight":"bold"})
    blue="#286589"; orange="#C26B39"; green="#238675"
    def finish(fig,name,foot="Source: UCI Online Retail · project-defined metrics, GBP"):
        fig.tight_layout(rect=(0,.05,1,1)); fig.text(.015,.012,foot,color="#666",fontsize=8)
        fig.savefig(figures/name,dpi=160); plt.close(fig)
    d=t["monthly_sales"]
    fig,ax=plt.subplots(figsize=(10,4.9))
    ax.bar(d.month,d.gross_purchase_gbp/1e6,color=[orange if p else blue for p in d.partial_month])
    ax.set(title="Monthly gross positive purchase value",ylabel="GBP (millions)",xlabel="Month")
    ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.15)
    finish(fig,"01_monthly_gross.png","Source: UCI Online Retail · orange = partial final month (through 9 December 2011)")
    fig,ax=plt.subplots(figsize=(10,4.9))
    ax.plot(d.month,d.gross_purchase_gbp/1e6,label="Gross purchase",lw=2.5,color=blue,marker="o")
    ax.plot(d.month,d.signed_value_gbp/1e6,label="Signed eligible value",lw=2,color=green,marker="o")
    ax.set(title="Gross purchases versus signed eligible transaction value",ylabel="GBP (millions)",xlabel="Month")
    ax.tick_params(axis="x",rotation=45); ax.legend(frameon=False); ax.grid(axis="y",alpha=.15)
    finish(fig,"02_gross_vs_signed.png","Source: UCI Online Retail · final month partial; signed value is not audited revenue")
    # Show international markets separately to prevent UK from dwarfing the bars.
    d=t["country_sales"]; d=d[d.country.ne("United Kingdom")].head(10).iloc[::-1]
    fig,ax=plt.subplots(figsize=(9,5.2)); bars=ax.barh(d.country,d.gross_purchase_gbp/1000,color=blue)
    ax.bar_label(bars,fmt="%.1f",padding=4); ax.set_xlim(0,d.gross_purchase_gbp.max()/1000*1.18)
    ax.set(title="Largest non-UK markets by gross purchases",xlabel="GBP (thousands)")
    finish(fig,"03_international_markets.png")
    d=t["product_sales"].head(10).iloc[::-1]
    # Use stock codes; full descriptions supplied in product_sales.csv.
    fig,ax=plt.subplots(figsize=(8.6,5.2)); bars=ax.barh(d.stock_code,d.gross_purchase_gbp/1000,color=orange)
    ax.bar_label(bars,fmt="%.1f",padding=4); ax.set_xlim(0,d.gross_purchase_gbp.max()/1000*1.2)
    ax.set(title="Leading stock codes by gross purchases",xlabel="GBP (thousands)",ylabel="Stock code")
    finish(fig,"04_stock_code_sales.png","Source: UCI Online Retail · includes fees/administrative codes if eligible; see the product table")
    d=t["customer_activity"]; fig,ax=plt.subplots(figsize=(7.5,4.7))
    bars=ax.bar(["One invoice","Two or more invoices"],d.customers,color=[blue,green])
    ax.bar_label(bars,padding=4); ax.set_ylim(0,d.customers.max()*1.2)
    ax.set(title="Repeat purchase activity among identified customers",ylabel="Customers")
    finish(fig,"05_repeat_customers.png","Source: UCI Online Retail · unidentified customers omitted; not lifetime retention")
    d=t["weekday_sales"].set_index("weekday").reindex(["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]).fillna(0)
    fig,ax=plt.subplots(figsize=(9,4.8)); bars=ax.bar(d.index,d.purchase_invoices,color=blue)
    ax.bar_label(bars,fmt="%.0f",padding=3); ax.set_ylim(0,d.purchase_invoices.max()*1.15)
    ax.set(title="Purchase invoices by recorded weekday",ylabel="Distinct invoices",xlabel="Weekday")
    ax.tick_params(axis="x",rotation=20); finish(fig,"06_weekday_invoices.png")
    d=t["monthly_sales"]; fig,ax=plt.subplots(figsize=(10,4.9))
    ax.bar(d.month,d.cancellation_value_gbp/1000,color=orange)
    ax.set(title="Recorded cancellation value by month",ylabel="GBP (thousands)",xlabel="Month")
    ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.15)
    finish(fig,"07_cancellations.png","Source: UCI Online Retail · C invoices with negative quantities and positive prices; final month partial")
    d=t["invoice_value_bands"]; fig,ax=plt.subplots(figsize=(8.4,4.8))
    bars=ax.bar(d.invoice_band,d.purchase_invoices,color=green); ax.bar_label(bars,fmt="%.0f",padding=3)
    ax.set_ylim(0,d.purchase_invoices.max()*1.2); ax.set(title="Distribution of gross purchase invoice values",ylabel="Purchase invoices",xlabel="Invoice value band")
    finish(fig,"08_invoice_bands.png")

def run(root=ROOT):
    root=Path(root); processed=root/"data/processed"; reports=root/"reports"; figures=reports/"figures"
    for p in (processed,reports,figures): p.mkdir(parents=True,exist_ok=True)
    raw=load_raw(root); df=prepare(raw)
    # Keep every source line; add flags and exact scaled monetary values. CSV and SQLite share the same grain.
    df.to_csv(processed/"transactions.csv",index=False)
    db=write_db(df,root); tables=sql_tables(db,root); kp=cross_check(df,tables)
    t=report_tables(tables,df)
    for name,table in t.items(): table.to_csv(reports/f"{name}.csv",index=False,float_format="%.4f")
    metrics={k:int(v) for k,v in kp.items()}
    for k,v in kp.items():
        if k.endswith("_1e4"): metrics[k[:-4]+"_gbp"]=float(v)/SCALE
    metrics.update(first_date=str(df.invoice_date.min()),last_date=str(df.invoice_date.max()),
        average_gross_invoice_gbp=metrics["gross_purchase_gbp"]/metrics["purchase_invoices"],
        cancellation_to_gross_pct=100*metrics["cancellation_value_1e4"]/metrics["gross_purchase_1e4"],
        uk_gross_share_pct=100*int(t["country_sales"].loc[t["country_sales"].country.eq("United Kingdom"),"gross_purchase_1e4"].iloc[0])/metrics["gross_purchase_1e4"],
        repeat_customer_pct=100*int(t["customer_activity"].loc[t["customer_activity"].customer_group.eq("two_or_more_invoices"),"customers"].iloc[0])/metrics["identified_customers"])
    audit={"source_shape":list(raw.shape),"source_missing_by_column":{k:int(v) for k,v in raw.isna().sum().items()},
          "exact_duplicate_after_first":int(raw.duplicated().sum()),"nonpositive_unit_price_lines":int(df.unit_price_1e4.le(0).sum()),
          "zero_quantity_lines":int(df.quantity.eq(0).sum()),"negative_quantity_lines":int(df.quantity.lt(0).sum()),
          "processed_rows":len(df),"unique_line_ids":int(df.line_id.nunique()),"sql_pandas_reconciliation":"passed"}
    (reports/"metrics.json").write_text(json.dumps(metrics,indent=2),encoding="utf-8")
    (reports/"data_quality.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    save_charts(t,figures)
    return t,metrics
