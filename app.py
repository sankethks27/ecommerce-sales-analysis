from pathlib import Path
import json
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"

st.set_page_config(page_title="E-commerce Sales Analysis", page_icon="🛒", layout="wide")

@st.cache_data
def load_csv(name):
    return pd.read_csv(REPORTS / name)

@st.cache_data
def load_metrics():
    with open(REPORTS / "metrics.json", encoding="utf-8") as f:
        return json.load(f)

m = load_metrics()
monthly = load_csv("monthly_sales.csv")
countries = load_csv("country_sales.csv")
products = load_csv("product_sales.csv")
customers = load_csv("customer_activity.csv")
weekdays = load_csv("weekday_sales.csv")
bands = load_csv("invoice_value_bands.csv")
kpis = load_csv("kpis.csv")
quality = json.loads((REPORTS / "data_quality.json").read_text(encoding="utf-8"))

st.title("🛒 E-commerce Sales Analysis")
st.caption("Project 03 · Real UCI Online Retail transactions · SQL · SQLite · Pandas")
st.info(
    "Historical transaction analysis for one UK-based online retailer, "
    "covering 1 December 2010 to 9 December 2011. Monetary measures are "
    "transaction-value proxies, not audited revenue, profit, or current market estimates."
)

a,b,c,d = st.columns(4)
a.metric("Source transaction lines", f"{m['source_lines']:,}")
b.metric("Purchase invoices", f"{m['purchase_invoices']:,}")
c.metric("Gross purchase value", f"£{m['gross_purchase_gbp']:,.2f}")
d.metric("Cancellation value", f"£{m['cancellation_value_gbp']:,.2f}")

tab1,tab2,tab3,tab4,tab5 = st.tabs(
    ["Sales over time", "Markets & products", "Customer activity", "Invoice patterns", "Data quality & methodology"]
)

with tab1:
    st.subheader("Monthly gross purchase value")
    st.caption("December 2011 is incomplete and should not be compared as a full month.")
    complete = monthly[~monthly["partial_month"].astype(bool)].copy()
    st.bar_chart(complete.set_index("month")["gross_purchase_gbp"])
    st.dataframe(monthly[["month","gross_purchase_gbp","cancellation_value_gbp","purchase_invoices","partial_month"]], use_container_width=True, hide_index=True)
    st.subheader("Purchase value by weekday")
    st.bar_chart(weekdays.set_index("weekday")["gross_purchase_gbp"])

with tab2:
    st.subheader("Top countries by gross purchase value")
    top_countries = countries.head(15).sort_values("gross_purchase_gbp")
    st.bar_chart(top_countries.set_index("country")["gross_purchase_gbp"])
    st.dataframe(countries.head(20), use_container_width=True, hide_index=True)
    st.subheader("Top recorded stock codes")
    st.dataframe(products.head(20)[["stock_code","representative_description","gross_purchase_gbp","purchase_quantity","purchase_invoices"]], use_container_width=True, hide_index=True)
    st.caption("Stock codes can include postage, manual and administrative entries; these are not exclusively merchandise.")

with tab3:
    st.subheader("Repeat purchase activity")
    st.dataframe(customers, use_container_width=True, hide_index=True)
    st.metric("Identified customers with 2+ purchase invoices", f"{m['repeat_customer_pct']:.1f}%")
    st.caption("Repeat customer means at least two distinct positive-purchase invoices in this observed period. It is not a lifetime retention measure. Unknown customer IDs are excluded from customer counts.")

with tab4:
    st.subheader("Invoice value bands")
    st.bar_chart(bands.set_index("invoice_band")["purchase_invoices"])
    st.dataframe(bands, use_container_width=True, hide_index=True)
    st.metric("Average gross purchase invoice value", f"£{m['average_gross_invoice_gbp']:,.2f}")
    st.metric("Cancellation value / gross purchase value", f"{m['cancellation_to_gross_pct']:.2f}%")
    st.caption("The cancellation ratio is a value ratio over the observed period, not a linked-order cancellation probability or true returns rate.")

with tab5:
    st.subheader("Data quality")
    st.write({"Original dataset shape": quality["source_shape"],
              "Processed rows": quality["processed_rows"],
              "Exact duplicate rows after first": quality["exact_duplicate_after_first"],
              "Missing customer IDs": quality["source_missing_by_column"]["CustomerID"],
              "Missing descriptions": quality["source_missing_by_column"]["Description"],
              "SQL/Pandas reconciliation": quality.get("sql_pandas_reconciliation","See repository reports")})
    st.subheader("Key financial definitions")
    st.markdown(
        """
        - **Gross purchase value:** positive-quantity, positive-price non-cancellation invoice lines.
        - **Cancellation value:** qualifying cancellation lines, shown as a positive amount.
        - **Signed eligible transaction value:** gross purchase value minus cancellation value plus signed other adjustments.
        - Lines with nonpositive prices or zero quantities are excluded from monetary KPIs but retained in normalized data and quality reports.
        - The source has 541,909 transaction lines, not 541,909 orders.
        """
    )
    st.markdown(
        """
        **Dataset:** [UCI Online Retail](https://archive.ics.uci.edu/dataset/352/online+retail), Chen (2015), DOI: 10.24432/C5BW33. Licensed CC BY 4.0.

        **Limitations:** One historical UK retailer; December 2011 is partial; customer IDs can be missing; duplicate rows are ambiguous. The data does not provide costs, margins, taxes, shipping or advertising attribution. Do not interpret these values as audited revenue or profit. Do not attempt to identify customers.
        """
    )
    st.subheader("SQL and Pandas KPI reconciliation")
    st.dataframe(kpis, use_container_width=True, hide_index=True)

st.divider()
st.caption("Reproducible analysis. See the GitHub README, SQL queries, data dictionary, source manifest and test results for full methodology and attribution.")
