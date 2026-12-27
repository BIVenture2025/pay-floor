#!/usr/bin/env python3
r"""build_report.py - the Power BI model and report of Pay Floor, written from code.
    python build_report.py --engine ../kit --out ../report --embed ../data              the data travels inside the model
    python build_report.py --engine ../kit --out ../report --data "C:\path\to\repo"     the model reads the CSV files from <path>\data"""
import argparse, base64, gzip, json, os, sys, uuid
ap = argparse.ArgumentParser(); ap.add_argument("--engine", required=True); ap.add_argument("--out", required=True); ap.add_argument("--data", default=""); ap.add_argument("--pages"); ap.add_argument("--embed", help="folder of the CSV files: packs them inside the model, so the online copy refreshes without a computer"); X = ap.parse_args()
sys.path.insert(0, os.path.join(X.engine, "lib")); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ds_kit as D  # noqa: E402
import pbir_kit as P  # noqa: E402
from measures import MEASURES, FUNCTIONS, COLOURS, FM  # noqa: E402
NAME = "P49_PayFloor"; NS = uuid.UUID("49494949-2026-5122-8495-494927122026")
tag = lambda *a: str(uuid.uuid5(NS, "/".join(a))); q = lambda n: n if n.replace("_", "").isalnum() else f"'{n}'"
DT = {"date": ("dateTime", "type date"), "text": ("string", "type text"), "int": ("int64", "Int64.Type"), "num": ("double", "type number")}
H = {"hide": 1}
TABLES = [
    ("Worker", "worker.csv", "One row per person on the made-up payroll. The yearly cost columns are worked out in the model.", [("Worker", "int", {"key": 1, "fmt": "0"}), ("Department", "text"), ("Job", "text", {"sort": "Job Order"}), ("Job Order", "int", {**H, "fmt": "0"}), ("Worker Type", "text"), ("Basic Pay", "int", {**H, "fmt": "#,0"}), ("Fixed Allowance", "int", {**H, "fmt": "#,0"}), ("Overtime Hours", "int", {**H, "fmt": "0"})]),
]
CALC = [("Overtime per Ringgit", "Local.Setting ( \"Overtime rate\" ) * 12 * DIVIDE ( Worker[Overtime Hours], Local.Setting ( \"Hours a month\" ) )", "0.00", "Extra overtime pay a year for RM1 more of monthly basic pay."),
        ("Bonus per Ringgit", "Local.Setting ( \"Bonus, months\" )", "0.00", "Extra bonus a year for RM1 more of monthly basic pay."),
        ("Contributions per Ringgit", "( 12 + Worker[Bonus per Ringgit] ) * RELATED ( Rate[EPF] ) + ( 12 + Worker[Overtime per Ringgit] ) * ( RELATED ( Rate[SOCSO] ) + RELATED ( Rate[EIS] ) ) + 12 * RELATED ( Rate[HRD Levy] )", "0.00", "Extra employer contributions a year for RM1 more of monthly basic pay. SOCSO and EIS also count overtime; EPF also counts bonus."),
        ("Year Cost per Ringgit", "12 + Worker[Overtime per Ringgit] + Worker[Bonus per Ringgit] + Worker[Contributions per Ringgit]", "0.00", "What RM1 more of monthly basic pay costs the employer in a year."),
        ("Overtime Now", "( Worker[Basic Pay] + Worker[Fixed Allowance] ) * Worker[Overtime per Ringgit]", "#,0", "Overtime pay a year today."),
        ("Year Cost Now", """VAR MonthPay = Worker[Basic Pay] + Worker[Fixed Allowance]
VAR YearBonus = Worker[Basic Pay] * Worker[Bonus per Ringgit]
VAR HigherPay = MonthPay > Local.Setting ( "EPF pay limit, RM" ) && Worker[Worker Type] = "Malaysian"
VAR EpfRate = IF ( HigherPay, Local.Setting ( "EPF above the limit" ), RELATED ( Rate[EPF] ) )
VAR InsuredPay = MIN ( Local.Setting ( "SOCSO and EIS pay limit, RM" ), MonthPay + DIVIDE ( Worker[Overtime Now], 12 ) )
RETURN
	12 * MonthPay + Worker[Overtime Now] + YearBonus + ( 12 * MonthPay + YearBonus ) * EpfRate + 12 * InsuredPay * ( RELATED ( Rate[SOCSO] ) + RELATED ( Rate[EIS] ) ) + 12 * MonthPay * RELATED ( Rate[HRD Levy] )""", "#,0", "What the person costs the employer in a year today.")]
import settings as ST
from guide import GUIDE_PAGES, WORDS, ASSUMPTIONS
BANDS = [(lo, lo + 100) for lo in range(1700, 2600, 100)] + [(2600, 100000)]
SETTINGS = [("Minimum wage today, RM", ST.OLD_FLOOR), ("New minimum wage, RM", ST.NEW_FLOOR), ("Pay gap kept, %", int(ST.GAP_KEPT * 100)), ("Pay limit, RM", ST.REACH), ("Bonus, months", ST.BONUS_MONTHS), ("Sales a year, RM", ST.SALES_RM), ("Hours a month", ST.HOURS_MONTH), ("Overtime rate", ST.OT_RATE), ("Months in 2027", ST.MONTHS_2027), ("Months a year", 12), ("Smallest amount named, RM", 50000), ("Lowest level shown", 10), ("Second level shown", 20), ("Third level shown", 30), ("Middle level", 50), ("EPF pay limit, RM", 5000), ("EPF above the limit", .12), ("SOCSO and EIS pay limit, RM", 6000)]
SMALL = [
    ("Setting", "Default choices and rules the report reads. Written from the settings file.", [("Setting", "text", {"key": 1}), ("Value", "num", {"fmt": "0.00"})], SETTINGS),
    ("Rate", "What the employer pays on top of wages, by type of worker.", [("Worker Type", "text", {"key": 1}), ("EPF", "num", {**H, "fmt": "0.00%"}), ("SOCSO", "num", {**H, "fmt": "0.00%"}), ("EIS", "num", {**H, "fmt": "0.00%"}), ("HRD Levy", "num", {**H, "fmt": "0.00%"})], ST.RATES),
    ("Choice", "Three ways to answer a new minimum wage.", [("Choice", "text", {"key": 1, "sort": "Choice Order"}), ("Choice Order", "int", {**H, "fmt": "0"}), ("Who gets a rise", "text")], [("Floor only", 1, "People under the new floor"), ("Keep part of the gap", 2, "Also people just above it, less and less"), ("Same rise for everyone up to the limit", 3, "Everyone up to the pay limit, in full")]),
    ("Bill Part", "The parts of the yearly bill.", [("Part", "text", {"sort": "Part Order"}), ("Part Order", "int", {**H, "key": 1, "fmt": "0"}), ("Role", "text", H)], [("Pay up to the floor", 1, "Floor"), ("Pay above it", 2, "Gap"), ("Overtime", 3, "Overtime"), ("Bonus", 4, "Bonus"), ("Contributions", 5, "Contributions")]),
    ("Pay Band", "Bands of monthly basic pay.", [("Pay Band", "text", {"sort": "From RM"}), ("From RM", "int", {**H, "key": 1, "fmt": "0"}), ("To RM", "int", {**H, "fmt": "0"})], [(f"{a:,}" if b < 9999 else f"{a:,}+", a, b) for a, b in BANDS]),
    ("Pay Step", "Steps on the pay ladder: one job against the job below it.", [("Step", "text", {"sort": "Step Order"}), ("Step Order", "int", {**H, "key": 1, "fmt": "0"}), ("Upper Job", "text", H), ("Lower Job", "text", H)], [("Senior operator over operator", 1, "Senior operator", "Operator"), ("Line leader over senior operator", 2, "Line leader", "Senior operator"), ("Supervisor over line leader", 3, "Supervisor", "Line leader")]),
    ("Ladder View", "Today, the floor alone, or your choice.", [("View", "text", {"sort": "View Order"}), ("View Order", "int", {**H, "key": 1, "fmt": "0"}), ("Choice Key", "text", H)], [("Today", 1, "Today"), ("Floor only", 2, "Floor only"), ("Your choice", 3, "Keep part of the gap")]),
    ("Pay Level", "Nine points on the pay ladder of Malaysian employees.", [("Level", "int", {**H, "key": 1, "fmt": "0"}), ("Pay Level", "text", {"sort": "Level"})], [(k, {10: "10% (lowest)", 50: "50% (middle)", 90: "90% (highest)"}.get(k, f"{k}%")) for k in range(10, 100, 10)]),
    ("Minimum Wage", "Minimum wage orders that fall inside the wage data.", [("From Date", "date", {"key": 1, "fmt": "d mmm yyyy"}), ("Monthly Rate", "int", {**H, "fmt": "#,0"})], ST.FLOORS),
    ("Guide Page", "What each page answers.", [("Order", "int", {**H, "key": 1, "fmt": "0"}), ("Page", "text", {"sort": "Order"}), ("Question", "text"), ("How to use it", "text")], [(i, *r) for i, r in enumerate(GUIDE_PAGES, 1)]),
    ("Word", "Terms used in the report.", [("Order", "int", {**H, "key": 1, "fmt": "0"}), ("Term", "text", {"sort": "Order"}), ("Meaning", "text")], [(i, *r) for i, r in enumerate(WORDS, 1)]),
    ("Assumption", "What the figures assume. Written from the settings file.", [("Order", "int", {**H, "key": 1, "fmt": "0"}), ("Assumption", "text", {"sort": "Order"}), ("Used", "text"), ("Basis", "text")], [(i, *r) for i, r in enumerate(ASSUMPTIONS, 1)]),
]
SERIES = [("New Floor", "The new minimum wage in ringgit a month. Set by a slider.", "GENERATESERIES ( 1700, 2500, 50 )", "int64", "#,0"), ("Gap Kept", "Share of the pay gap to keep, in percent. Set by a slider.", "GENERATESERIES ( 0, 100, 10 )", "int64", "0"),
          ("Pay Limit", "Monthly basic pay at which the kept gap has faded out. Set by a slider.", "GENERATESERIES ( 2200, 4000, 100 )", "int64", "#,0"), ("Floor Step", "The points on the curve: levels of the minimum wage.", "GENERATESERIES ( 1700, 2500, 100 )", "int64", "#,0"), ("Gap Step", "Shares of the pay gap on the chart, in percent.", "GENERATESERIES ( 20, 100, 20 )", "int64", "0")]
REL = [("Worker", "Worker Type", "Rate", "Worker Type"), ("Wage Level", "Level", "Pay Level", "Level")]
WAGE_URL = "https://storage.dosm.gov.my/labour/formal_wages_percentile.csv"; WAGE_COLS = [("Month", "date", {"fmt": "mmm yyyy"}), ("Level", "int", {**H, "fmt": "0"}), ("Pay", "int", {**H, "fmt": "#,0"}), ("Source", "text", H)]
S_ = os.path.join(X.out, NAME + ".SemanticModel")
def W(p, x):
    p = os.path.join(S_, p); os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="") as fh: fh.write(x.replace("\r\n", "\n").replace("\n", "\r\n"))
def cols_(n, cols):
    x = ""
    for c in cols:
        cn, k = c[0], c[1]; o = c[2] if len(c) > 2 else {}
        x += f"\tcolumn {q(cn)}\n" + ("\t\tisKey\n" if o.get("key") else "") + f"\t\tdataType: {DT[k][0]}\n" + ("\t\tisHidden\n" if o.get("hide") else "") + (f"\t\tformatString: {o['fmt']}\n" if o.get("fmt") else "")
        x += f"\t\tlineageTag: {tag(n, cn)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {o.get('src', cn)}\n" + (f"\t\tsortByColumn: {q(o['sort'])}\n" if o.get("sort") else "") + "\n\t\tannotation SummarizationSetBy = Automatic\n\n"
    return x
def calc(n):
    return "".join(f"\t/// {d}\n\tcolumn {q(c)} =\n" + "\n".join("\t\t\t" + l for l in x.split("\n")) + f"\n\t\tisHidden\n\t\tformatString: {f}\n\t\tlineageTag: {tag(n, c)}\n\t\tsummarizeBy: none\n\n\t\tannotation SummarizationSetBy = Automatic\n\n" for c, x, f, d in CALC)
def source(f):
    """The M steps that read one CSV: from the data folder, or packed inside the model."""
    csv_ = "[Delimiter=\",\", Encoding=65001, QuoteStyle=QuoteStyle.Csv]"
    if not X.embed: return f"\t\t\t\t    Source = Csv.Document(File.Contents(DataFolder & \"\\data\\{f}\"), {csv_}),\n"
    z = base64.b64encode(gzip.compress(open(os.path.join(X.embed, f), "rb").read(), 9, mtime=0)).decode(); n = 30000
    return "\t\t\t\t    Packed = Text.Combine({\n" + ",\n".join(f"\t\t\t\t        \"{z[i:i + n]}\"" for i in range(0, len(z), n)) + f"}}),\n\t\t\t\t    Source = Csv.Document(Binary.Decompress(Binary.FromText(Packed, BinaryEncoding.Base64), Compression.GZip), {csv_}),\n"
def model(t):
    order = []
    for n, f, doc, cols in TABLES:
        order.append(n); ty = ", ".join('{"%s", %s}' % ((c[2] if len(c) > 2 else {}).get("src", c[0]), DT[c[1]][1]) for c in cols)
        W(f"definition/tables/{n}.tmdl", f"/// {doc}\ntable {q(n)}\n\tlineageTag: {tag(n)}\n\n" + cols_(n, cols) + calc(n) + f"\tpartition {q(n)} = m\n\t\tmode: import\n\t\tsource =\n\t\t\t\tlet\n" + source(f) +
          f"\t\t\t\t    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),\n\t\t\t\t    Typed = Table.TransformColumnTypes(Promoted, {{{ty}}}, \"en-US\")\n\t\t\t\tin\n\t\t\t\t    Typed\n\n\tannotation PBI_ResultType = Table\n\n")
    z = base64.b64encode(gzip.compress(open(os.path.join(HERE, "..", "data", "formal_wages_percentile.csv"), "rb").read(), 9, mtime=0)).decode(); order.append("Wage Level")
    W("definition/tables/Wage Level.tmdl", f"/// Monthly pay at nine points of the pay ladder, Malaysian employees. Read from the Department of Statistics at every refresh; a saved copy is used only when the site does not answer.\ntable 'Wage Level'\n\tlineageTag: {tag('Wage Level')}\n\n" + cols_("Wage Level", WAGE_COLS) + f"""\tpartition 'Wage Level' = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t    Live = try Binary.Buffer(Web.Contents("{WAGE_URL}")),
\t\t\t\t    Saved = Binary.Decompress(Binary.FromText("{z}", BinaryEncoding.Base64), Compression.GZip),
\t\t\t\t    Raw = Csv.Document(if Live[HasError] then Saved else Live[Value], [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
\t\t\t\t    Promoted = Table.PromoteHeaders(Raw, [PromoteAllScalars=true]),
\t\t\t\t    Long = Table.UnpivotOtherColumns(Promoted, {{"date"}}, "Point", "Value"),
\t\t\t\t    Shaped = Table.FromColumns({{Long[date], List.Transform(Long[Point], each Text.AfterDelimiter(_, "p")), Long[Value]}}, {{"Month", "Level", "Pay"}}),
\t\t\t\t    Typed = Table.TransformColumnTypes(Shaped, {{{{"Month", type date}}, {{"Level", Int64.Type}}, {{"Pay", Int64.Type}}}}, "en-US"),
\t\t\t\t    Marked = Table.AddColumn(Typed, "Source", each if Live[HasError] then "saved copy of 27 December 2026" else "read live", type text)
\t\t\t\tin
\t\t\t\t    Marked

\tannotation PBI_ResultType = Table

""")
    mt = {"date": "date", "text": "text", "int": "Int64.Type", "num": "number"}
    for n, doc, cols, rows in SMALL:
        order.append(n); body = ",".join("{" + ",".join(f'"{v}"' if c[1] == "text" else "#date({}, {}, {})".format(*map(int, v.split("-"))) if c[1] == "date" else str(v) for v, c in zip(r, cols)) + "}" for r in rows); ty = ", ".join(('#"%s" = %s' if " " in c[0] else "%s = %s") % (c[0], mt[c[1]]) for c in cols)
        W(f"definition/tables/{n}.tmdl", f"/// {doc}\ntable {q(n)}\n\tlineageTag: {tag(n)}\n\n" + cols_(n, cols) + f"\tpartition {q(n)} = m\n\t\tmode: import\n\t\tsource =\n\t\t\t\tlet\n\t\t\t\t    Rows = {{{body}}},\n\t\t\t\t    Result = #table(type table [{ty}], Rows)\n\t\t\t\tin\n\t\t\t\t    Result\n\n\tannotation PBI_ResultType = Table\n\n")
    for n, doc, dax, dt, fmt in SERIES:
        W(f"definition/tables/{n}.tmdl", f"/// {doc}\ntable {q(n)}\n\tlineageTag: {tag(n)}\n\n\tcolumn {q(n)}\n\t\tdataType: {dt}\n\t\tformatString: {fmt}\n\t\tlineageTag: {tag(n, n)}\n\t\tsummarizeBy: none\n\t\tsourceColumn: [Value]\n\n\t\textendedProperty ParameterMetadata =\n\t\t\t\t{{\n\t\t\t\t  \"version\": 0\n\t\t\t\t}}\n\n\t\tannotation SummarizationSetBy = Automatic\n\n\tpartition {q(n)} = calculated\n\t\tmode: import\n\t\tsource = {dax}\n\n\tannotation PBI_Id = {tag('id', n).replace('-', '')}\n\n")
    x = f"/// All measures, in folders.\ntable _Measures\n\tlineageTag: {tag('_Measures')}\n\n"
    for n, dax, fmt, folder, doc in MEASURES + [(f"Colour {a}", f'"{t[k]}" // dax-ok: STATIC_TEXT a palette colour', "", "Colours", f"From the design system: {k}.") for a, k in COLOURS]:
        x += f"\t/// {doc}\n"; f = FM.get(fmt, fmt)
        x += (f"\tmeasure {q(n)} =\n" + "\n".join("\t\t\t" + l for l in dax.split("\n")) + "\n") if "\n" in dax else f"\tmeasure {q(n)} = {dax}\n"
        x += (f"\t\tformatString: {f}\n" if f else "") + ("\t\tisHidden\n" if folder == "Colours" else "") + f"\t\tdisplayFolder: {folder}\n\t\tlineageTag: {tag('m', n)}\n\n"
    x += f"\tcolumn Blank\n\t\tdataType: string\n\t\tisHidden\n\t\tlineageTag: {tag('_Measures', 'Blank')}\n\t\tsummarizeBy: none\n\t\tsourceColumn: Blank\n\n\t\tannotation SummarizationSetBy = Automatic\n\n\tpartition _Measures = m\n\t\tmode: import\n\t\tsource =\n\t\t\t\tlet\n\t\t\t\t    Result = #table(type table [Blank = text], {{}})\n\t\t\t\tin\n\t\t\t\t    Result\n\n\tannotation PBI_ResultType = Table\n\n".replace("{{}}", "{}")
    W("definition/tables/_Measures.tmdl", x); order.append("_Measures")
    W("definition/functions.tmdl", "".join(f"/// {d}\nfunction '{n}' =\n\t\t{a} =>\n" + "\n".join("\t\t\t" + l for l in b.split("\n")) + f"\n\tlineageTag: {tag('f', n)}\n\n" for n, a, b, d in FUNCTIONS))
    if not X.embed: W("definition/expressions.tmdl", f'expression DataFolder = "{X.data}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n\tlineageTag: {tag("DataFolder")}\n\n\tannotation PBI_ResultType = Text\n\n')
    W("definition/database.tmdl", "database\n\tcompatibilityLevel: 1702\n\n")
    W("definition/model.tmdl", "model Model\n\tculture: en-MY\n\tdefaultPowerBIDataSourceVersion: powerBI_V3\n\tdiscourageImplicitMeasures\n\tsourceQueryCulture: en-MY\n\tdataAccessOptions\n\t\tlegacyRedirects\n\t\treturnErrorValuesAsNull\n\n" f"annotation PBI_QueryOrder = {json.dumps(([] if X.embed else ['DataFolder']) + order)}\n\nannotation __PBI_TimeIntelligenceEnabled = 0\n\nannotation PBI_ProTooling = [\"DevMode\"]\n\n" + "".join(f"ref table {q(n)}\n" for n in order + [s[0] for s in SERIES]) + "\n")
    W("definition/relationships.tmdl", "".join(f"relationship {tag('r', *r)}\n\tfromColumn: {q(r[0])}.{q(r[1])}\n\ttoColumn: {q(r[2])}.{q(r[3])}\n\n" for r in REL))
    P.write_json(os.path.join(S_, "definition.pbism"), {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json", "version": "4.2", "settings": {"qnaEnabled": False}})
    P.write_json(os.path.join(S_, ".platform"), {"$schema": P.SCHEMA["platform"], "metadata": {"type": "SemanticModel", "displayName": NAME}, "config": {"version": "2.0", "logicalId": tag("model", NAME)}})
import pages as PG  # noqa: E402
if __name__ == "__main__":
    pg = PG.pages(D, P); want = X.pages.split(",") if X.pages else list(pg); pg = {k: v for k, v in pg.items() if k in want}
    k0 = next(iter(pg.values()))[1]; model(k0.t); rep = os.path.join(X.out, NAME + ".Report")
    for p, (label, k, vis) in pg.items(): k.write_page(rep, p, label, vis)
    k0.write_report(rep, f"../{NAME}.SemanticModel", list(pg), NAME)
    print(NAME, len(MEASURES), "measures,", len(FUNCTIONS), "functions,", sum(len(v[2]) for v in pg.values()), "visuals,", len(pg), "pages")
