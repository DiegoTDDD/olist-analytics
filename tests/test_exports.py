"""The two Parquet exports: same rows as the models, stable order, no internal columns,
and money as DOUBLE for Power BI."""

import duckdb
import pyarrow.parquet as pq
import pytest

import export_marts
import export_powerbi


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "olist.duckdb"
    con = duckdb.connect(str(path))
    con.execute(
        "CREATE TABLE fct_orders AS SELECT * FROM (VALUES "
        "('o2', 10.50::DECIMAL(18,2), TIMESTAMP '2018-01-01'), "
        "('o1', 3.25::DECIMAL(18,2), TIMESTAMP '2018-01-02')) "
        "t(order_id, order_value, source_updated_at)"
    )
    con.execute(
        "CREATE TABLE fct_order_items AS SELECT * FROM (VALUES ('o1', 2, 1.00::DECIMAL(18,2)), "
        "('o1', 1, 2.00::DECIMAL(18,2))) t(order_id, order_item_id, price)"
    )
    for table, key in [("dim_customers", "customer_id"), ("dim_products", "product_id"),
                       ("dim_sellers", "seller_id")]:
        con.execute(f"CREATE TABLE {table} AS SELECT * FROM (VALUES ('b'), ('a')) t({key})")
    con.execute("CREATE TABLE dim_dates AS SELECT DATE '2018-01-02' AS date_day "
                "UNION ALL SELECT DATE '2018-01-01'")
    con.close()
    return path


def test_the_dashboard_export_is_sorted_and_drops_the_watermark(database, tmp_path):
    target = tmp_path / "marts" / "fct_orders.parquet"
    assert export_marts.export(database, target) == 2
    table = pq.read_table(target)
    assert table.column("order_id").to_pylist() == ["o1", "o2"]
    assert "source_updated_at" not in table.column_names


def test_the_power_bi_export_writes_every_table_with_money_as_double(database, tmp_path):
    rows = export_powerbi.export(database, tmp_path / "powerbi")
    assert rows == {"fct_orders": 2, "fct_order_items": 2, "dim_customers": 2,
                    "dim_products": 2, "dim_sellers": 2, "dim_dates": 2}
    orders = pq.read_table(tmp_path / "powerbi" / "fct_orders.parquet")
    assert str(orders.schema.field("order_value").type) == "double"
    assert "source_updated_at" not in orders.column_names
    items = pq.read_table(tmp_path / "powerbi" / "fct_order_items.parquet")
    assert items.column("order_item_id").to_pylist() == [1, 2]
