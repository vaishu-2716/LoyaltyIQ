"""
LoyaltyIQ - runs the full analysis.

Steps:
  1. Loads the raw CSVs into a SQLite database (data/loyaltyiq.db)
  2. Runs the SQL analysis views in sql/02_analysis.sql
  3. Exports every view to data/output/ as CSV (these feed the Power BI dashboard)
  4. Prints the key business insights

Run:  python src/run_analysis.py
"""

from pathlib import Path
import sqlite3
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW, OUT, SQL = ROOT / "data" / "raw", ROOT / "data" / "output", ROOT / "sql"
DB = ROOT / "data" / "loyaltyiq.db"

VIEWS = {
    "v_kpi_overview": "kpi_overview.csv",
    "v_rfm_segments": "customer_segments.csv",
    "v_segment_summary": "segment_summary.csv",
    "v_at_risk_customers": "at_risk_customers.csv",
    "v_monthly_kpis": "monthly_kpis.csv",
    "v_reward_summary": "reward_summary.csv",
    "v_redeemer_comparison": "redeemer_comparison.csv",
}


def load(con):
    con.executescript((SQL / "01_schema.sql").read_text())
    for table in ["customers", "transactions", "redemptions"]:
        df = pd.read_csv(RAW / f"{table}.csv")
        df.to_sql(table, con, if_exists="append", index=False)
        print(f"  loaded {table:<13} {len(df):>7,} rows")
    con.executescript((SQL / "02_analysis.sql").read_text())


def data_checks(con):
    """Basic quality checks before trusting the numbers."""
    checks = {
        "transactions with no matching customer":
            "SELECT COUNT(*) FROM transactions t LEFT JOIN customers c USING(customer_id) WHERE c.customer_id IS NULL",
        "transactions with amount <= 0":
            "SELECT COUNT(*) FROM transactions WHERE amount_inr <= 0",
        "customers who redeemed more points than they earned":
            "SELECT COUNT(*) FROM v_customer_metrics WHERE points_balance < 0",
        "purchases dated before the member joined":
            "SELECT COUNT(*) FROM transactions t JOIN customers c USING(customer_id) WHERE t.transaction_date < c.join_date",
    }
    for name, q in checks.items():
        n = con.execute(q).fetchone()[0]
        print(f"  {'OK ' if n == 0 else 'FAIL'} {name}: {n}")


def export(con):
    OUT.mkdir(parents=True, exist_ok=True)
    frames = {}
    for view, file in VIEWS.items():
        df = pd.read_sql(f"SELECT * FROM {view}", con)
        df.to_csv(OUT / file, index=False)
        frames[view] = df
        print(f"  {file:<26} {len(df):>6,} rows")
    return frames


def insights(f):
    k = f["v_kpi_overview"].iloc[0]
    seg = f["v_segment_summary"].set_index("segment")
    risk = f["v_at_risk_customers"]
    red = f["v_redeemer_comparison"].set_index("member_type")
    rw = f["v_reward_summary"]

    champs = seg.loc["Champions"]
    print("\n================  KEY INSIGHTS  ================")
    print(f"Members: {int(k.total_members):,} | active in last 90 days: {int(k.active_members_90d):,} "
          f"({100 * k.active_members_90d / k.total_members:.1f}%)")
    print(f"Revenue: Rs.{k.total_revenue:,.0f} | avg order: Rs.{k.avg_order_value:,.0f} | "
          f"repeat purchase rate: {k.repeat_purchase_rate_pct}%")
    print(f"Points: {int(k.points_earned):,} earned, {int(k.points_redeemed):,} redeemed "
          f"-> redemption rate {k.redemption_rate_pct}%")
    print(f"1. Champions are {champs.pct_customers}% of buyers but bring {champs.pct_revenue}% of revenue.")
    hv = risk[risk.value_band == "High"]
    print(f"2. {len(risk):,} members are at risk of leaving; they spent Rs.{risk.spend_last_12m.sum():,.0f} "
          f"in the last 12 months. {len(hv):,} of them are high-value (Rs.40k+ lifetime).")
    print(f"   At-risk members still hold {int(risk.points_balance.sum()):,} unredeemed points "
          f"- a ready-made hook for a win-back offer.")
    r1, r0 = red.loc["Redeemed at least once"], red.loc["Never redeemed"]
    print(f"3. Members who redeemed at least once spend {r1.avg_lifetime_spend / r0.avg_lifetime_spend:.1f}x more "
          f"(Rs.{r1.avg_lifetime_spend:,.0f} vs Rs.{r0.avg_lifetime_spend:,.0f}) and "
          f"{r1.pct_active_90d}% are still active vs {r0.pct_active_90d}%.")
    top = rw.iloc[0]
    print(f"4. '{top.reward_type}' is the most used reward ({top.pct_points}% of points redeemed).")
    lost = seg.loc[["Lost", "Cannot Lose Them", "At Risk"]]
    print(f"5. Lost + At Risk + Cannot Lose Them = {lost.customers.sum():,} members "
          f"({lost.pct_customers.sum():.1f}% of the base).")
    print("\nSegment summary:")
    print(seg[["customers", "pct_customers", "pct_revenue", "avg_lifetime_spend", "avg_recency_days",
               "redemption_rate_pct"]].sort_values("pct_revenue", ascending=False).to_string())


def main():
    if DB.exists():
        DB.unlink()
    with sqlite3.connect(DB) as con:
        print("Loading data...")
        load(con)
        print("Data quality checks...")
        data_checks(con)
        print("Exporting outputs for Power BI...")
        frames = export(con)
        insights(frames)


if __name__ == "__main__":
    main()
