"""Generate the Power BI project (PBIP) for the Olist star schema.

    python powerbi/build_pbip.py

Writes powerbi/OlistDeliveries.pbip with its semantic model (TMDL) and report (PBIR). The model
imports the six Parquet files from data/powerbi/ (written by export_powerbi.py) through the
DataFolder parameter; open the .pbip in Power BI Desktop, set DataFolder to the absolute path of
data/powerbi on your machine and refresh.

Everything is generated from this file so the model, the measures and the pages can be reviewed
as code and rebuilt identically.
"""

from __future__ import annotations

import json
import os
import shutil
import uuid
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
NAME = "OlistDeliveries"
# Where Power BI looks for the Parquet files: a URL or a local folder. Change it in Power BI
# (Transform data > Edit parameters) or set OLIST_PBI_FOLDER before generating.
# Default: the committed files on GitHub, so the report refreshes with no setup. A local folder
# (for example C:\olist-analytics\data\powerbi) works too.
DEFAULT_FOLDER = os.environ.get(
    "OLIST_PBI_FOLDER", "https://raw.githubusercontent.com/DiegoTDDD/olist-analytics/main/data/powerbi"
)

SCHEMA = "https://developer.microsoft.com/json-schemas/fabric"
VISUAL_SCHEMA = f"{SCHEMA}/item/report/definition/visualContainer/2.4.0/schema.json"
PAGE_SCHEMA = f"{SCHEMA}/item/report/definition/page/2.0.0/schema.json"

# Theme colors, shared by the theme file and by explicit formatting below.
NAVY, TEAL, AMBER, INK, MUTED, PAPER, CARD = "#13233A", "#0B7A70", "#B45309", "#13233A", "#5B6676", "#F3F5F7", "#FFFFFF"


def uid(seed: str) -> str:
    """Stable 20-character id, so regenerating does not churn every file name."""
    return uuid.uuid5(uuid.NAMESPACE_URL, f"olist-powerbi/{seed}").hex[:20]


def guid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"olist-powerbi/{seed}"))


# ---------------------------------------------------------------- semantic model

# (name, source column or DAX, dataType, formatString or None, extra props)
Column = tuple[str, str, str, str | None, dict[str, Any]]

# table -> (parquet file, [(column name, source column, dataType, formatString or None, extra props)])
TABLES: dict[str, tuple[str, list[Column]]] = {
    "Orders": ("fct_orders", [
        ("Order ID", "order_id", "string", None, {}),
        ("Customer ID", "customer_id", "string", None, {"isHidden": True}),
        ("Status", "status", "string", None, {}),
        ("Purchase date", "purchase_date", "dateTime", "yyyy-mm-dd", {}),
        ("Amount paid", "total_payment_value", "decimal", "\\R$ #,0.00", {}),
        ("Installments", "max_installments", "int64", "0", {}),
        ("Items", "item_count", "int64", "0", {}),
        ("Item value", "total_item_price", "decimal", "\\R$ #,0.00", {}),
        ("Freight", "total_freight", "decimal", "\\R$ #,0.00", {}),
        ("Rating", "review_score", "int64", "0", {}),
        ("Days to delivery", "delivery_days", "int64", "0", {}),
        ("Days late", "delay_days", "int64", "0", {}),
        ("Late", "is_delayed", "boolean", None, {}),
    ]),
    "Items": ("fct_order_items", [
        ("Order ID", "order_id", "string", None, {"isHidden": True}),
        ("Item", "order_item_id", "int64", "0", {}),
        ("Product ID", "product_id", "string", None, {"isHidden": True}),
        ("Seller ID", "seller_id", "string", None, {"isHidden": True}),
        ("Status", "status", "string", None, {}),
        ("Purchase date", "purchase_date", "dateTime", "yyyy-mm-dd", {"isHidden": True}),
        ("Price", "price", "decimal", "\\R$ #,0.00", {}),
        ("Freight", "freight_value", "decimal", "\\R$ #,0.00", {}),
        ("Late", "is_delayed", "boolean", None, {}),
        ("Days late", "delay_days", "int64", "0", {}),
        ("Rating", "review_score", "int64", "0", {}),
    ]),
    "Customers": ("dim_customers", [
        ("Customer ID", "customer_id", "string", None, {"isHidden": True}),
        ("Customer unique ID", "customer_unique_id", "string", None, {}),
        ("ZIP prefix", "customer_zip_code_prefix", "string", None, {}),
        ("City", "customer_city", "string", None, {}),
        ("State", "customer_state", "string", None, {"dataCategory": "StateOrProvince"}),
    ]),
    "Products": ("dim_products", [
        ("Product ID", "product_id", "string", None, {"isHidden": True}),
        ("Category source", "product_category_name", "string", None, {"isHidden": True}),
        ("Category (Portuguese)", "category_name_pt", "string", None, {"isHidden": True}),
        ("Category (English source)", "category_name_english", "string", None, {"isHidden": True}),
        ("Weight (g)", "product_weight_g", "int64", "#,0", {}),
        ("Length (cm)", "product_length_cm", "int64", "0", {}),
        ("Height (cm)", "product_height_cm", "int64", "0", {}),
        ("Width (cm)", "product_width_cm", "int64", "0", {}),
        ("Photos", "product_photos_qty", "int64", "0", {}),
    ]),
    "Sellers": ("dim_sellers", [
        ("Seller ID", "seller_id", "string", None, {}),
        ("ZIP prefix", "seller_zip_code_prefix", "string", None, {}),
        ("City", "seller_city", "string", None, {}),
        ("Seller state", "seller_state", "string", None, {"dataCategory": "StateOrProvince"}),
    ]),
    "Calendar": ("dim_dates", [
        ("Date", "date_day", "dateTime", "yyyy-mm-dd", {"isKey": True}),
        ("Year", "year", "int64", "0", {"summarizeBy": "none"}),
        ("Quarter", "quarter", "int64", "0", {"summarizeBy": "none"}),
        ("Month number", "month", "int64", "0", {"summarizeBy": "none", "isHidden": True}),
        ("Day", "day", "int64", "0", {"summarizeBy": "none"}),
        ("Weekday number", "day_of_week", "int64", "0", {"summarizeBy": "none", "isHidden": True}),
        ("Weekday name", "day_name", "string", None, {"isHidden": True}),
        ("Month name", "month_name", "string", None, {"isHidden": True}),
        ("Weekend", "is_weekend", "boolean", None, {}),
    ]),
}  # fmt: skip

M_TYPES = {"string": "type text", "dateTime": "type date", "decimal": "Currency.Type", "int64": "Int64.Type",
           "boolean": "type logical", "double": "type number"}  # fmt: skip

# table -> [(name, DAX, dataType, formatString, extra props)]
CALC_COLUMNS: dict[str, list[Column]] = {
    "Orders": [
        ("Delay band", """
VAR d = Orders[Days late]
RETURN
    SWITCH (
        TRUE (),
        ISBLANK ( d ), "Not delivered",
        d <= 0, "On time",
        d >= 11, "11+ days",
        d = 1, "1 day",
        FORMAT ( d, "0" ) & " days"
    )""", "string", None, {"sortByColumn": "Delay band order"}),
        ("Delay band order", """
VAR d = Orders[Days late]
RETURN SWITCH ( TRUE (), ISBLANK ( d ), 99, d <= 0, 0, d >= 11, 11, d )""", "int64", "0",
         {"isHidden": True, "summarizeBy": "none"}),
    ],
    "Products": [
        # The English names come as "health_beauty": shown as "Health beauty". Olist's translation file
        # has no entry for two categories, and 610 products have no category at all.
        ("Category", """
VAR src = Products[Category source]
VAR eng =
    SWITCH (
        TRUE (),
        ISBLANK ( src ), "uncategorized",
        src = "pc_gamer", "gaming_pc",
        src = "portateis_cozinha_e_preparadores_de_alimentos", "portable_kitchen_and_food_preparers",
        ISBLANK ( Products[Category (English source)] ), src,
        Products[Category (English source)]
    )
VAR raw = SUBSTITUTE ( eng, "_", " " )
RETURN UPPER ( LEFT ( raw, 1 ) ) & MID ( raw, 2, LEN ( raw ) )""", "string", None, {}),
    ],
    "Calendar": [
        ("Year-month", "'Calendar'[Year] * 100 + 'Calendar'[Month number]", "int64", "0",
         {"isHidden": True, "summarizeBy": "none"}),
        ("Month", 'FORMAT ( \'Calendar\'[Date], "mmm/yy" )', "string", None, {"sortByColumn": "Year-month"}),
    ],
}  # fmt: skip

DELIVERED = 'Orders[Status] = "delivered"'

# (name, DAX, formatString, display folder, description)
MEASURES = [
    ("Revenue", "SUM ( Orders[Amount paid] )", "\\R$ #,0", "Sales",
     "Sum of the amount paid for the orders, all payment methods."),
    ("Orders (count)", "COUNTROWS ( Orders )", "#,0", "Sales", "Number of orders."),
    ("Average order value", "DIVIDE ( [Revenue], [Orders (count)] )", "\\R$ #,0.00", "Sales",
     "Revenue divided by the number of orders."),
    ("Revenue prior year",
     "CALCULATE ( [Revenue], SAMEPERIODLASTYEAR ( 'Calendar'[Date] ) )", "\\R$ #,0", "Sales",
     "Revenue in the same period of the previous year."),
    ("Year-over-year growth %",
     "VAR anterior = [Revenue prior year]\nRETURN IF ( NOT ISBLANK ( anterior ), DIVIDE ( [Revenue] - anterior, anterior ) )",
     "+0.0%;-0.0%;0.0%", "Sales", "Change in revenue against the same period of the previous year."),
    ("Delivered orders", f"CALCULATE ( [Orders (count)], {DELIVERED} )", "#,0", "Delivery",
     "Orders with status delivered."),
    ("Late orders", f"CALCULATE ( [Orders (count)], {DELIVERED}, Orders[Late] = TRUE () )", "#,0",
     "Delivery", "Delivered orders that arrived after the promised day."),
    ("% late", "DIVIDE ( [Late orders], [Delivered orders] )", "0.0%", "Delivery",
     "Share of delivered orders that arrived after the promised day."),
    ("Average days to delivery", f"CALCULATE ( AVERAGE ( Orders[Days to delivery] ), {DELIVERED} )", "0.0",
     "Delivery", "Average days from purchase to delivery."),
    ("Average rating", "AVERAGE ( Orders[Rating] )", "0.00", "Satisfaction",
     "Average review score (1 to 5), using each order's latest review."),
    ("Average rating (delivered)",
     f"CALCULATE ( [Average rating], {DELIVERED}, NOT ISBLANK ( Orders[Days late] ) )", "0.00", "Satisfaction",
     "Average rating of delivered orders only, the basis of the delay analysis."),
    ("% 1-star",
     "DIVIDE (\n    CALCULATE ( COUNTROWS ( Orders ), Orders[Rating] = 1 ),\n"
     "    CALCULATE ( COUNTROWS ( Orders ), NOT ISBLANK ( Orders[Rating] ) )\n)",
     "0.0%", "Satisfaction", "Share of reviews scoring 1."),
    ("% 1-star (delivered)",
     f"CALCULATE ( [% 1-star], {DELIVERED}, NOT ISBLANK ( Orders[Days late] ) )", "0.0%", "Satisfaction",
     "Share of 1-star reviews among delivered orders."),
    ("Rating on time", f"CALCULATE ( [Average rating], {DELIVERED}, Orders[Late] = FALSE () )", "0.00",
     "Satisfaction", "Average rating of orders delivered by the promised day."),
    ("Rating when late", f"CALCULATE ( [Average rating], {DELIVERED}, Orders[Late] = TRUE () )", "0.00",
     "Satisfaction", "Average rating of orders delivered after the promised day."),
    ("Rating points lost to delay", "[Rating on time] - [Rating when late]", "0.00", "Satisfaction",
     "Rating difference between on-time and late orders."),
    ("Revenue (full months)",
     "VAR mes = SELECTEDVALUE ( 'Calendar'[Year-month] )\nRETURN IF ( mes >= 201701 && mes <= 201808, [Revenue] )",
     "\\R$ #,0", "Sales",
     "Revenue from Jan 2017 to Aug 2018 only: the months before and after have few orders and distort the series."),
    ("% late (full months)",
     "VAR mes = SELECTEDVALUE ( 'Calendar'[Year-month] )\nRETURN IF ( mes >= 201701 && mes <= 201808, [% late] )",
     "0.0%", "Delivery",
     "% of late deliveries from Jan 2017 to Aug 2018 only, for the same reason."),
    ("Sales (items)", "SUM ( Items[Price] )", "\\R$ #,0", "Categories and sellers",
     "Sum of the price of the items sold, without freight."),
    ("Orders with the item", "DISTINCTCOUNT ( Items[Order ID] )", "#,0", "Categories and sellers",
     "Orders that contain at least one item of the selection."),
    ("% late (items)",
     'VAR entregues = CALCULATE ( DISTINCTCOUNT ( Items[Order ID] ), Items[Status] = "delivered" )\n'
     'VAR atrasados = CALCULATE ( DISTINCTCOUNT ( Items[Order ID] ), Items[Status] = "delivered", Items[Late] = TRUE () )\n'
     "RETURN DIVIDE ( atrasados, entregues )",
     "0.0%", "Categories and sellers", "Share of delivered orders with items of the selection that arrived late."),
    ("Average rating (items)",
     "AVERAGEX (\n    VALUES ( Items[Order ID] ),\n    CALCULATE ( MAX ( Items[Rating] ) )\n)", "0.00",
     "Categories and sellers", "Average rating per order that contains items of the selection (each order counts once)."),
    ("% late (100+ orders)",
     'VAR entregues = CALCULATE ( DISTINCTCOUNT ( Items[Order ID] ), Items[Status] = "delivered" )\n'
     "RETURN IF ( entregues >= 100, [% late (items)] )",
     "0.0%", "Categories and sellers",
     "% late (items) only where there are at least 100 delivered orders: with fewer, the rate is noise."),
]  # fmt: skip

RELATIONSHIPS = [
    ("Orders", "Purchase date", "Calendar", "Date"),
    ("Orders", "Customer ID", "Customers", "Customer ID"),
    ("Items", "Order ID", "Orders", "Order ID"),
    ("Items", "Product ID", "Products", "Product ID"),
    ("Items", "Seller ID", "Sellers", "Seller ID"),
]


def q(name: str) -> str:
    """Quote a TMDL object name when it needs it."""
    return name if name.replace("_", "").isalnum() and name.isascii() else "'" + name.replace("'", "''") + "'"


def dax_block(expr: str, indent: str) -> str:
    expr = expr.strip("\n")
    if "\n" not in expr:
        return " " + expr
    body = "\n".join(indent + "\t" + line for line in expr.split("\n"))
    return f" ```\n{body}\n{indent}\t```"


def props(extra: dict, indent: str) -> list[str]:
    out = []
    for k, v in extra.items():
        if v is True:
            out.append(f"{indent}{k}")
        elif k == "sortByColumn":
            out.append(f"{indent}{k}: {q(v)}")
        else:
            out.append(f"{indent}{k}: {v}")
    return out


def table_tmdl(table: str) -> str:
    source, columns = TABLES[table]
    lines = [f"table {q(table)}", f"\tlineageTag: {guid('t/' + table)}"]
    if table == "Calendar":
        lines.append("\tdataCategory: Time")
    lines.append("")
    for name, src, dtype, fmt, extra in columns:
        lines += [f"\tcolumn {q(name)}", f"\t\tdataType: {dtype}"]
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        extra = dict(extra)
        summarize = extra.pop("summarizeBy", "none" if dtype in ("string", "dateTime", "boolean") else "sum")
        if src.endswith("_id") or "zip" in src:
            summarize = "none"
        lines.append(f"\t\tlineageTag: {guid('c/' + table + '/' + name)}")
        lines.append(f"\t\tsummarizeBy: {summarize}")
        lines.append(f"\t\tsourceColumn: {src}")
        lines += props(extra, "\t\t")
        lines += ["", "\t\tannotation SummarizationSetBy = User", ""]
    for name, dax, dtype, fmt, extra in CALC_COLUMNS.get(table, []):
        lines.append(f"\tcolumn {q(name)} ={dax_block(dax, chr(9))}")
        lines.append(f"\t\tdataType: {dtype}")
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        extra = dict(extra)
        summarize = extra.pop("summarizeBy", "none")
        lines.append(f"\t\tlineageTag: {guid('cc/' + table + '/' + name)}")
        lines.append(f"\t\tsummarizeBy: {summarize}")
        lines += props(extra, "\t\t")
        lines += ["", "\t\tannotation SummarizationSetBy = User", ""]
    types = ", ".join(f'{{"{src}", {M_TYPES[dtype]}}}' for _, src, dtype, _, _ in columns)
    lines += [
        f"\tpartition {q(table)} = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\t\tlet",
        "\t\t\t\t    File = if Text.StartsWith ( DataFolder, \"http\" )",
        f'\t\t\t\t        then Binary.Buffer ( Web.Contents ( DataFolder & "/{source}.parquet" ) )',
        f'\t\t\t\t        else File.Contents ( DataFolder & "\\{source}.parquet" ),',
        "\t\t\t\t    Source = Parquet.Document ( File ),",
        f"\t\t\t\t    Typed = Table.TransformColumnTypes ( Source, {{{types}}} )",
        "\t\t\t\tin",
        "\t\t\t\t    Typed",
        "",
        "\tannotation PBI_ResultType = Table",
        "",
    ]
    return "\n".join(lines)


def measures_tmdl() -> str:
    lines = ["table Metrics", f"\tlineageTag: {guid('t/Metrics')}", ""]
    for name, dax, fmt, folder, desc in MEASURES:
        lines.append(f"\t/// {desc}")
        lines.append(f"\tmeasure {q(name)} ={dax_block(dax, chr(9))}")
        lines.append(f"\t\tformatString: {fmt}")
        lines.append(f"\t\tdisplayFolder: {folder}")
        lines.append(f"\t\tlineageTag: {guid('m/' + name)}")
        lines.append("")
    # A measure-only table still needs one hidden column and a partition.
    lines += [
        "\tcolumn Column",
        "\t\tdataType: string",
        "\t\tisHidden",
        f"\t\tlineageTag: {guid('c/Metrics/Column')}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: [Column]",
        "",
        "\t\tannotation SummarizationSetBy = Automatic",
        "",
        "\tpartition Metrics = calculated",
        "\t\tmode: import",
        '\t\tsource = ROW ( "Column", "" )',
        "",
        "\tannotation PBI_Id = medidas",
        "",
    ]
    return "\n".join(lines)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def write_json(path: Path, obj: dict) -> None:
    write(path, json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def platform(kind: str, display: str) -> dict:
    return {
        "$schema": f"{SCHEMA}/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": kind, "displayName": display},
        "config": {"version": "2.0", "logicalId": guid("platform/" + kind)},
    }


def build_model(root: Path) -> None:
    sm = root / f"{NAME}.SemanticModel"
    write_json(sm / ".platform", platform("SemanticModel", NAME))
    write_json(sm / "definition.pbism", {
        "$schema": f"{SCHEMA}/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2", "settings": {},
    })  # fmt: skip
    d = sm / "definition"
    write(d / "database.tmdl", "database\n\tcompatibilityLevel: 1600\n")
    all_tables = list(TABLES) + ["Metrics"]
    write(d / "model.tmdl", "\n".join([
        "model Model",
        "\tculture: en-US",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: en-US",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        "annotation __PBI_TimeIntelligenceEnabled = 0",
        "",
        "annotation PBI_QueryOrder = " + json.dumps(["DataFolder", *TABLES], ensure_ascii=False),
        "",
        *[f"ref table {q(t)}" for t in all_tables],
        "",
        "ref cultureInfo en-US",
        "",
    ]))  # fmt: skip
    write(d / "expressions.tmdl", "\n".join([
        "/// Local folder or web address holding the Parquet files from export_powerbi.py (data/powerbi).",
        f'expression DataFolder = "{DEFAULT_FOLDER}" meta [IsParameterQuery = true, Type = "Text", '
        "IsParameterQueryRequired = true]",
        f"\tlineageTag: {guid('e/DataFolder')}",
        "",
        "\tannotation PBI_ResultType = Text",
        "",
    ]))  # fmt: skip
    write(d / "cultures" / "en-US.tmdl", "cultureInfo en-US\n")
    for t in TABLES:
        write(d / "tables" / f"{t}.tmdl", table_tmdl(t))
    write(d / "tables" / "Metrics.tmdl", measures_tmdl())
    rel = []
    for ft, fc, tt, tc in RELATIONSHIPS:
        rel += [f"relationship {guid('r/' + ft + fc)}", f"\tfromColumn: {q(ft)}.{q(fc)}", f"\ttoColumn: {q(tt)}.{q(tc)}", ""]
    write(d / "relationships.tmdl", "\n".join(rel))


# ---------------------------------------------------------------- report

def lit(value) -> dict:
    if isinstance(value, bool):
        v = "true" if value else "false"
    elif isinstance(value, int):
        v = f"{value}L"
    elif isinstance(value, float):
        v = f"{value}D"
    else:
        v = "'" + str(value).replace("'", "''") + "'"
    return {"expr": {"Literal": {"Value": v}}}


def color(hex_: str) -> dict:
    return {"solid": {"color": lit(hex_)}}


def field(kind: str, table: str, prop: str) -> dict:
    return {kind: {"Expression": {"SourceRef": {"Entity": table}}, "Property": prop}}


def proj(kind: str, table: str, prop: str, label: str | None = None) -> dict:
    p = {"field": field(kind, table, prop), "queryRef": f"{table}.{prop}", "nativeQueryRef": prop}
    if label:
        p["displayName"] = label
    return p


def M(prop: str, label: str | None = None) -> dict:
    return proj("Measure", "Metrics", prop, label)


def C(table: str, prop: str, label: str | None = None) -> dict:
    return proj("Column", table, prop, label)


def container(title: str | None, *, show_title: bool = True, bg: bool = True) -> dict:
    out = {
        "background": [{"properties": {"show": lit(bg), "color": color(CARD), "transparency": lit(0.0)}}],
        "border": [{"properties": {"show": lit(False)}}],
        "dropShadow": [{"properties": {"show": lit(False)}}],
        "padding": [{"properties": {"top": lit(10.0), "bottom": lit(10.0), "left": lit(14.0), "right": lit(14.0)}}],
        "visualHeader": [{"properties": {"show": lit(False)}}],
    }
    if title and show_title:
        out["title"] = [{"properties": {
            "show": lit(True), "text": lit(title), "fontColor": color(INK), "fontSize": lit(12.0),
            "bold": lit(True), "fontFamily": lit("Segoe UI Semibold"),
        }}]  # fmt: skip
    else:
        out["title"] = [{"properties": {"show": lit(False)}}]
    return out


class Page:
    def __init__(self, key: str, display: str):
        self.key, self.display = key, display
        self.name = uid("page/" + key)
        self.visuals: list[dict] = []

    def add(self, key: str, x, y, w, h, visual: dict) -> None:
        self.visuals.append({
            "$schema": VISUAL_SCHEMA,
            "name": uid(f"visual/{self.key}/{key}"),
            "position": {"x": x, "y": y, "z": (len(self.visuals) + 1) * 1000, "height": h, "width": w,
                         "tabOrder": (len(self.visuals) + 1) * 1000},
            "visual": visual,
        })  # fmt: skip

    def text(self, key, x, y, w, h, runs: list[tuple[str, str, str, bool]]):
        """runs: (text, size, color, bold); a run ending with \\n starts a new paragraph."""
        paragraphs, current = [], []
        for text, size, col, bold in runs:
            style = {"fontSize": size, "color": col, "fontFamily": "Segoe UI Semibold" if bold else "Segoe UI"}
            if bold:
                style["fontWeight"] = "bold"
            current.append({"value": text.rstrip("\n"), "textStyle": style})
            if text.endswith("\n"):
                paragraphs.append({"textRuns": current})
                current = []
        if current:
            paragraphs.append({"textRuns": current})
        self.add(key, x, y, w, h, {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": paragraphs}}]},
            "visualContainerObjects": container(None, bg=False),
            "drillFilterOtherVisuals": True,
        })  # fmt: skip

    def card(self, key, x, y, w, h, measure: str, label: str, value_color: str = INK, units: float = 1.0):
        """units: 1 = none, so values never carry a locale-dependent suffix such as "Mi"."""
        self.add(key, x, y, w, h, {
            "visualType": "card",
            "query": {"queryState": {"Values": {"projections": [M(measure, label)]}}},
            "objects": {
                "labels": [{"properties": {"color": color(value_color), "fontSize": lit(22.0),
                                           "fontFamily": lit("Segoe UI Semibold"), "labelDisplayUnits": lit(units)}}],
                "categoryLabels": [{"properties": {"show": lit(True), "color": color(MUTED), "fontSize": lit(10.0)}}],
            },
            "visualContainerObjects": container(None),
            "drillFilterOtherVisuals": True,
        })  # fmt: skip

    def slicer(self, key, x, y, w, h, table, column, title):
        self.add(key, x, y, w, h, {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [C(table, column)]}}},
            "objects": {
                "data": [{"properties": {"mode": lit("Dropdown")}}],
                "header": [{"properties": {"show": lit(True), "text": lit(title), "fontColor": color(MUTED),
                                           "textSize": lit(10.0)}}],
                "items": [{"properties": {"fontColor": color(INK), "textSize": lit(11.0)}}],
            },
            "visualContainerObjects": container(None),
            "syncGroup": {"groupName": f"{table}.{column}", "fieldChanges": True, "filterChanges": True},
            "drillFilterOtherVisuals": True,
        })  # fmt: skip

    def chart(self, key, x, y, w, h, vtype, title, roles: dict, sort=None, objects=None, filters=None):
        query: dict[str, Any] = {"queryState": {role: {"projections": ps} for role, ps in roles.items()}}
        if sort:
            kind, table, prop, direction = sort
            query["sortDefinition"] = {"sort": [{"field": field(kind, table, prop), "direction": direction}],
                                       "isDefaultSort": False}  # fmt: skip
        self.add(key, x, y, w, h, {
            "visualType": vtype,
            "query": query,
            "objects": objects or {},
            "visualContainerObjects": container(title),
            "drillFilterOtherVisuals": True,
        })  # fmt: skip
        if filters:
            self.visuals[-1]["filterConfig"] = {"filters": filters}

    def json(self) -> dict:
        return {
            "$schema": PAGE_SCHEMA,
            "name": self.name,
            "displayName": self.display,
            "displayOption": "FitToPage",
            "height": 720,
            "width": 1280,
            "objects": {"background": [{"properties": {"color": color(PAPER), "transparency": lit(0.0)}}]},
        }


def axis_objects(fill: str, line: str | None = None, labels: bool = True, legend: bool = False) -> dict:
    obj = {
        "dataPoint": [{"properties": {"fill": color(fill)}}],
        "categoryAxis": [{"properties": {"labelColor": color(MUTED), "fontSize": lit(9.0), "showAxisTitle": lit(False)}}],
        "valueAxis": [{"properties": {"show": lit(False), "gridlineShow": lit(False), "showAxisTitle": lit(False),
                                      "secShowAxisTitle": lit(False), "secLabelColor": color(MUTED)}}],
        "labels": [{"properties": {"show": lit(labels), "color": color(INK), "fontSize": lit(9.0),
                                   "labelOverflow": lit(True), "labelDisplayUnits": lit(1.0)}}],
        "legend": [{"properties": {"show": lit(legend), "position": lit("Top"), "labelColor": color(MUTED)}}],
    }
    if line:
        obj["lineStyles"] = [{"properties": {"strokeWidth": lit(3)}}]
    return obj


def build_pages(stats: dict) -> list[Page]:
    p1 = Page("overview", "Overview")
    p1.text("title", 24, 10, 820, 76, [
        ("Olist: sales, deliveries and satisfaction\n", "20pt", INK, True),
        (stats["subtitle"] + "\n", "10pt", MUTED, False),
    ])
    p1.slicer("year", 880, 18, 180, 58, "Calendar", "Year", "Year")
    p1.slicer("state", 1076, 18, 180, 58, "Customers", "State", "Customer state")
    cards = [("Revenue", "Revenue", INK), ("Orders (count)", "Orders", INK),
             ("Average order value", "Average order value", INK), ("% late", "Late deliveries", AMBER),
             ("Average rating", "Average rating (1 to 5)", TEAL)]  # fmt: skip
    for i, (m, label, col) in enumerate(cards):
        p1.card(f"card{i}", 24 + i * 248, 92, 236, 96, m, label, col)
    p1.chart("monthly", 24, 204, 812, 500, "lineClusteredColumnComboChart",
             "Revenue by month (columns) and late deliveries (line)",
             {"Category": [C("Calendar", "Month")], "Y": [M("Revenue (full months)", "Revenue")],
              "Y2": [M("% late (full months)", "% late")]},
             sort=("Column", "Calendar", "Month", "Ascending"),
             objects={**axis_objects(NAVY, line=AMBER, labels=False, legend=True),
                      "dataPoint": [{"properties": {"fill": color(NAVY)}, "selector": {"metadata": "Metrics.Revenue (full months)"}},
                                    {"properties": {"fill": color(AMBER)}, "selector": {"metadata": "Metrics.% late (full months)"}}]})  # fmt: skip
    p1.chart("states", 848, 204, 408, 500, "clusteredBarChart", "Revenue by customer state",
             {"Category": [C("Customers", "State")], "Y": [M("Revenue")]},
             sort=("Measure", "Metrics", "Revenue", "Descending"), objects=axis_objects(TEAL))

    p2 = Page("delay", "Delay and rating")
    p2.text("title", 24, 10, 1232, 80, [
        (stats["headline"] + "\n", "20pt", INK, True),
        (stats["curve"] + "\n", "10pt", MUTED, False),
    ])
    p2.chart("curve", 24, 100, 812, 436, "lineClusteredColumnComboChart",
             "Average rating (columns) and share of 1-star reviews (line) by days late, delivered orders",
             {"Category": [C("Orders", "Delay band")], "Y": [M("Average rating (delivered)", "Average rating")],
              "Y2": [M("% 1-star (delivered)", "% 1-star")]},
             sort=("Column", "Orders", "Delay band", "Ascending"),
             objects={**axis_objects(TEAL, line=AMBER, labels=True, legend=True),
                      "dataPoint": [{"properties": {"fill": color(TEAL)}, "selector": {"metadata": "Metrics.Average rating (delivered)"}},
                                    {"properties": {"fill": color(AMBER)}, "selector": {"metadata": "Metrics.% 1-star (delivered)"}}]})  # fmt: skip
    small = [("Late orders", "Late orders", AMBER), ("% late", "Late deliveries", AMBER),
             ("Rating on time", "Rating on time", TEAL), ("Rating when late", "Rating when late", AMBER)]  # fmt: skip
    for i, (m, label, col) in enumerate(small):
        p2.card(f"card{i}", 848 + (i % 2) * 208, 100 + (i // 2) * 102, 200, 94, m, label, col)
    p2.chart("late_states", 848, 304, 408, 400, "clusteredBarChart", "Late deliveries by customer state",
             {"Category": [C("Customers", "State")], "Y": [M("% late")]},
             sort=("Measure", "Metrics", "% late", "Descending"), objects=axis_objects(AMBER))
    p2.text("decision", 24, 548, 812, 156, [
        ("What to do about it\n", "13pt", INK, True),
        (stats["decision"] + "\n", "11pt", INK, False),
        ("Correlation in observed data: late orders may differ in other ways too.\n", "9pt", MUTED, False),
    ])

    p3 = Page("categories", "Categories and sellers")
    p3.text("title", 24, 10, 1232, 76, [
        ("Where we sell and where we are late\n", "20pt", INK, True),
        ("Sales without freight by product category; delay and rating measured per order that contains the item.\n",
         "10pt", MUTED, False),
    ])
    # Light bars with dark labels at the bar end: the longest bar keeps its value (an outside label has
    # no room there and Power BI drops it), and labels that spill past a short bar stay readable.
    cats_objects = axis_objects("#9FB8D6")
    cats_objects["labels"][0]["properties"].update({"labelPosition": lit("InsideEnd"), "labelDensity": lit(100.0), "labelPrecision": lit(0)})
    cats_objects["categoryAxis"][0]["properties"]["maxMarginFactor"] = lit(45.0)
    p3.chart("cats", 24, 92, 520, 612, "clusteredBarChart", "Sales by category",
             {"Category": [C("Products", "Category")], "Y": [M("Sales (items)")]},
             sort=("Measure", "Metrics", "Sales (items)", "Descending"), objects=cats_objects)
    p3.chart("table", 556, 92, 700, 330, "tableEx", "Categories: sales, delay and rating",
             {"Values": [C("Products", "Category"), M("Sales (items)", "Sales"),
                         M("Orders with the item", "Orders"), M("% late (items)", "Late"),
                         M("Average rating (items)", "Average rating")]},
             sort=("Measure", "Metrics", "Sales (items)", "Descending"),
             objects={"values": [{"properties": {"fontSize": lit(10.0)}}],
                      "columnHeaders": [{"properties": {"fontSize": lit(10.0), "fontColor": color(MUTED)}}]})  # fmt: skip
    # Seller states as bars: São Paulo has ~70k orders, which squeezed every other state into one corner
    # of a scatter. States with under 100 delivered orders (AM has 3) are left out.
    sellers_objects = axis_objects("#9CCFC9")
    sellers_objects["labels"][0]["properties"].update(
        {"labelPosition": lit("InsideEnd"), "labelDensity": lit(100.0), "labelPrecision": lit(1)})
    p3.chart("sellers", 556, 434, 700, 270, "clusteredBarChart",
             "Late deliveries by seller state (states with 100+ orders)",
             {"Category": [C("Sellers", "Seller state")], "Y": [M("% late (100+ orders)", "Late")],
              "Tooltips": [M("Orders with the item", "Orders")]},
             sort=("Measure", "Metrics", "% late (100+ orders)", "Descending"), objects=sellers_objects)
    return [p1, p2, p3]


def theme() -> dict:
    return {
        "name": "Olist",
        "dataColors": [NAVY, TEAL, AMBER, "#4C6A92", "#7FB8B1", "#D89A5B", "#9AA5B4"],
        "background": CARD,
        "foreground": INK,
        "tableAccent": TEAL,
        "textClasses": {
            "callout": {"fontFace": "Segoe UI Semibold", "fontSize": 26, "color": INK},
            "title": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": INK},
            "header": {"fontFace": "Segoe UI Semibold", "fontSize": 12, "color": INK},
            "label": {"fontFace": "Segoe UI", "fontSize": 10, "color": MUTED},
        },
    }


def build_report(root: Path, stats: dict) -> None:
    rp = root / f"{NAME}.Report"
    write_json(rp / ".platform", platform("Report", NAME))
    write_json(rp / "definition.pbir", {
        "$schema": f"{SCHEMA}/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": f"../{NAME}.SemanticModel"}},
    })  # fmt: skip
    base_dir = rp / "StaticResources" / "SharedResources" / "BaseThemes"
    base_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "BaseThemes" / "CY24SU10.json", base_dir / "CY24SU10.json")
    write_json(rp / "StaticResources" / "RegisteredResources" / "OlistTheme.json", theme())
    d = rp / "definition"
    write_json(d / "version.json", {"$schema": f"{SCHEMA}/item/report/definition/versionMetadata/1.0.0/schema.json",
                                    "version": "2.0.0"})  # fmt: skip
    write_json(d / "report.json", {
        "$schema": f"{SCHEMA}/item/report/definition/report/3.0.0/schema.json",
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": {"visual": "1.8.95", "report": "2.0.95",
                                                                         "page": "1.3.95"}, "type": "SharedResources"},
            "customTheme": {"name": "OlistTheme.json", "reportVersionAtImport": {"visual": "2.1.0", "report": "2.1.0",
                                                                                 "page": "2.0.0"},
                            "type": "RegisteredResources"},
        },
        "resourcePackages": [
            {"name": "SharedResources", "type": "SharedResources",
             "items": [{"name": "CY24SU10", "path": "BaseThemes/CY24SU10.json", "type": "BaseTheme"}]},
            {"name": "RegisteredResources", "type": "RegisteredResources",
             "items": [{"name": "OlistTheme.json", "path": "OlistTheme.json", "type": "CustomTheme"}]},
        ],
        "objects": {"outspacePane": [{"properties": {"expanded": lit(False)}}]},
        "settings": {"useStylableVisualContainerHeader": True, "exportDataMode": "AllowSummarized",
                     "defaultDrillFilterOtherVisuals": True, "allowChangeFilterTypes": True,
                     "useEnhancedTooltips": True, "useDefaultAggregateDisplayName": True,
                     # Number and date formats follow en-US whatever language Power BI Desktop runs in.
                     "locale": "en-US"},
    })  # fmt: skip
    pages = build_pages(stats)
    write_json(d / "pages" / "pages.json", {
        "$schema": f"{SCHEMA}/item/report/definition/pagesMetadata/1.0.0/schema.json",
        "pageOrder": [p.name for p in pages], "activePageName": pages[0].name,
    })  # fmt: skip
    for p in pages:
        write_json(d / "pages" / p.name / "page.json", p.json())
        for v in p.visuals:
            write_json(d / "pages" / p.name / "visuals" / v["name"] / "visual.json", v)


def stats_from_data() -> dict:
    """Texts on the pages, computed from the exported data so they always match it."""
    import duckdb

    folder = (HERE.parent / "data" / "powerbi").as_posix()
    con = duckdb.connect()
    o = f"'{folder}/fct_orders.parquet'"
    n, first, last = con.execute(f"select count(*), min(purchase_date), max(purchase_date) from {o}").fetchall()[0]
    late = con.execute(f"select avg(is_delayed::int) from {o} where status = 'delivered'").fetchall()[0][0]
    by_day = dict(con.execute(
        f"select least(greatest(delay_days, 0), 11), avg(review_score) from {o} "
        "where status = 'delivered' and delay_days is not null group by 1"
    ).fetchall())
    # The plateau is the average of orders 11 or more days late; the turn is the first day whose
    # average is within 0.15 of it (single days beyond that are a few hundred orders each, noisy).
    floor = by_day[11]
    turn = next(d for d in range(1, 12) if by_day[d] <= floor + 0.15)
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()

    def r2(x: float) -> str:
        return f"{x:.2f}"

    return {
        "subtitle": f"{n:,} orders from {months[first.month - 1]} {first.year} to {months[last.month - 1]} {last.year}"
        " · public Olist data, modeled in dbt",
        "headline": f"Every day of delay lowers the rating, up to day {turn}",
        "curve": f"{late * 100:.1f}% of deliveries arrive late. On time, the average rating is {r2(by_day[0])}; "
        f"1 day late, {r2(by_day[1])}; {turn} days late, {r2(by_day[turn])}. After that it stays near {r2(floor)}.",
        "decision": "Logistics money pays off within the first week of delay: turning a 3-day delay into 1 day "
        f"recovers {r2(by_day[1] - by_day[3])} rating points; cutting a 20-day delay to 12 days changes almost "
        "nothing. The priority is the orders that have just missed their promised day.",
    }


def main() -> None:
    root = Path(os.environ.get("OLIST_PBI_OUT", HERE))
    for old in (root / f"{NAME}.SemanticModel", root / f"{NAME}.Report"):
        shutil.rmtree(old, ignore_errors=True)
    write_json(root / f"{NAME}.pbip", {
        "$schema": f"{SCHEMA}/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": f"{NAME}.Report"}}],
        "settings": {"enableAutoRecovery": True},
    })  # fmt: skip
    build_model(root)
    build_report(root, stats_from_data())
    print(f"wrote {root / (NAME + '.pbip')}")


if __name__ == "__main__":
    main()
