from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Olist Analytics", layout="wide")

# The committed export of fct_orders (see export_marts.py), so the dashboard needs no database.
FCT_ORDERS = Path(__file__).resolve().parent / "data" / "marts" / "fct_orders.parquet"


def load(query):
    return _query(query, FCT_ORDERS.stat().st_mtime)


# Streamlit Cloud updates a running app in place on a push and keeps cached results whose
# function code did not change; the file's modification time in the arguments makes a new
# committed file replace the cached one.
@st.cache_data
def _query(query, mtime):
    con = duckdb.connect()
    con.execute(f"CREATE VIEW fct_orders AS SELECT * FROM read_parquet('{FCT_ORDERS.as_posix()}')")
    df = con.execute(query).fetchdf()
    con.close()
    return df

st.title("Olist E-Commerce Analytics")
st.markdown("How late delivery affects customer satisfaction")

# --- KPIs ---
kpis = load("""
    select
        count(*) as total_orders,
        round(avg(review_score), 2) as avg_score,
        -- late share of delivered orders, the same base as the Power BI report
        round(100.0 * count(*) filter (where status = 'delivered' and is_delayed)
              / count(*) filter (where status = 'delivered'), 1) as pct_delayed
    from fct_orders
""")

c1, c2, c3 = st.columns(3)
c1.metric("Total orders", f"{int(kpis.total_orders[0]):,}")
c2.metric("Avg. review score", kpis.avg_score[0])
c3.metric("Late deliveries", f"{kpis.pct_delayed[0]}%", help="Share of delivered orders that arrived after the promised day")

st.divider()

# --- Delay vs satisfaction ---
st.subheader("Review score by delay bucket")
delay = load("""
    select
        case
            when delay_days <= 0 then '1. On time or early'
            when delay_days between 1 and 5 then '2. 1-5 days late'
            when delay_days between 6 and 15 then '3. 6-15 days late'
            else '4. 16+ days late'
        end as delay_bucket,
        round(avg(review_score), 2) as avg_score,
        count(*) as orders
    from fct_orders
    where review_score is not null and delay_days is not null
    group by delay_bucket
    order by delay_bucket
""")

fig = px.bar(delay, x="delay_bucket", y="avg_score", text="avg_score",
             labels={"delay_bucket": "Delivery outcome", "avg_score": "Avg. review score"},
             color="avg_score", color_continuous_scale="RdYlGn")
fig.update_traces(textposition="outside")
st.plotly_chart(fig, width="stretch")

st.divider()

# --- Score distribution ---
st.subheader("Distribution of review scores")
dist = load("""
    select review_score, count(*) as orders
    from fct_orders
    where review_score is not null
    group by review_score
    order by review_score
""")
fig2 = px.bar(dist, x="review_score", y="orders",
              labels={"review_score": "Review score", "orders": "Number of orders"})
st.plotly_chart(fig2, width="stretch")