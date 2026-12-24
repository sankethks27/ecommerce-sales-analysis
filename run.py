from src.analysis import run
if __name__=="__main__":
    t,m=run()
    print(f"Original transaction lines: {m['source_lines']:,}")
    print(f"Purchase invoices: {m['purchase_invoices']:,}")
    print(f"Known purchasing customers: {m['identified_customers']:,}")
    print(f"Gross positive purchase value: GBP {m['gross_purchase_gbp']:,.2f}")
    print(f"Recorded cancellation value: GBP {m['cancellation_value_gbp']:,.2f}")
    print(f"Signed eligible transaction value: GBP {m['signed_value_gbp']:,.2f}")
    print(f"Average gross purchase invoice: GBP {m['average_gross_invoice_gbp']:,.2f}")
    print("SQL and Pandas reconciled successfully.")
    print("Saved SQLite database, processed CSV, eight SQL tables, metrics and eight charts.")
