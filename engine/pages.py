"""The five pages, built with kit/lib/ds_kit.py. All pages use the Finance profile, palette Ink."""
def pages(D, P):
    s, b, num, lng = P.s, P.b, P.num, P.lng
    K = lambda **k: D.Kit("ink", "finance", base_profile="finance", **k)
    NAV = 488; out = {}
    def sync(v, group): v["visual"]["syncGroup"] = {"groupName": group, "fieldChanges": True, "filterChanges": True}; return v
    def slider(k, name, box, table, title, default, alt):
        """A number slider with one value. The default is stored in the file."""
        return sync(k._v(name, "slicer", box, {"queryState": {"Values": {"projections": [{**k.col(table, table), "active": True}]}}},
                 {"data": [{"properties": {"mode": s("Single"), "numericStart": num(default)}}],
                  "general": [{"properties": {"filter": {"filter": {"Approach": 2, "From": [{"Name": "p", "Entity": table, "Type": 0}], "Where": [{"Condition": {"Comparison": {"ComparisonKind": 0,
                              "Left": {"Column": {"Expression": {"SourceRef": {"Source": "p"}}, "Property": table}}, "Right": {"Literal": {"Value": f"{default}L"}}}}}]}}}}],
                  "header": [{"properties": {"show": b(True), "text": s(title), "textSize": num(k.t["size"]["body"]), "fontFamily": s(k.t["text"]), "fontColor": P.color(k.t["ink_2"])}}],
                  "numericInputStyle": [{"properties": {"textSize": num(k.t["size"]["title"]), "fontFamily": s(k.t["strong"]), "fontColor": P.color(k.t["ink"])}}],
                  "slider": [{"properties": {"show": b(True), "color": P.color(k.t["anchor"])}}]}, alt=alt), title)
    def departments(k, name, box):
        """The new list slicer (November 2026). First use in the engine."""
        t = k.t; d = {"id": "default"}
        return k._v(name, "listSlicer", box, {"queryState": {"Values": {"projections": [{**k.col("Worker", "Department"), "active": True}]}}},
                 {"selection": [{"properties": {"singleSelect": b(False)}}],
                  "value": [{"properties": {"fontFamily": s(t["text"]), "fontSize": num(t["size"]["body"]), "fontColor": P.color(t["ink"])}, "selector": d}]},
                 ("text", "Department"), ("text", "Empty means all"), "List filter: department.")
    def waterfall(k, name, *a, **kw):
        """Every step is a cost: one colour, not the green the visual gives to an increase."""
        v = k.chart(name, "waterfallChart", *a, **kw); v["visual"]["objects"]["sentimentColors"] = [{"properties": {"increaseFill": P.color(k.t["anchor"]), "decreaseFill": P.color(k.t["ink_3"]), "totalFill": P.color(k.t["ink"])}}]; return v
    def controls(k):
        at = lambda i: k.grid.at("sliders", i * 4, 4)
        return [slider(k, "slFloor", at(0), "New Floor", "New floor, RM a month", 2000, "Slider: new minimum wage in ringgit a month."),
                slider(k, "slGap", at(1), "Gap Kept", "Share of the pay gap to keep, %", 50, "Slider: share of the pay gap to keep, in percent."),
                slider(k, "slLimit", at(2), "Pay Limit", "Kept gap fades out at a pay of, RM", 2600, "Slider: basic pay at which the kept gap has faded out.")]
    def frame(top=80):
        k = K(header=80); g = k.grid
        if top: g.row("sliders", top); g.row("cards", k.t["card_px"], section=False)
        else: g.row("cards", k.t["card_px"])
        g.row("main", None); return k, g
    # ------------------------------------------------ 1 Bill
    k, g = frame()
    out["PageBill"] = ("Bill", k, k.shell("Headline Bill", "Footer", nav_width=NAV) + controls(k) + [
        k.card("kpis", g.at("cards", 0, 12), [("Floor Only Cost", "The floor alone, a year", "Ref Floor Only"), ("Gap Cost", "Keeping part of the gap adds", "Ref Gap"), ("Chosen Cost", "Your choice, a year", "Ref Chosen"), ("Cost of One Ringgit", "RM1 more of monthly pay costs", "Ref One Ringgit")],
               "Four figures: yearly cost of the floor alone, cost of keeping part of the gap, total of your choice, and yearly cost of one more ringgit of monthly pay.", units={"Floor Only Cost": 1000000, "Gap Cost": 1000000, "Chosen Cost": 1000000}, precision=2),
        waterfall(k, "parts", g.at("main", 0, 7), k.col("Bill Part", "Part"), [k.m("Bill Part Cost", "Cost")], ("text", "What the bill is made of"), "Sub Bill", "Waterfall chart of the yearly cost: pay up to the floor, pay above it, overtime, bonus and contributions.", labels=True, units=1000, precision=0, sort=P.by_column("Bill Part", "Part")),
        k.chart("depts", "clusteredBarChart", g.at("main", 7, 5), k.col("Worker", "Department"), [k.m("Chosen Cost", "Your choice")], ("text", "Where the cost falls"), ("text", "RM thousand a year, your choice"), "Bar chart of the yearly cost of your choice by department.", colours=["anchor"], labels=True, units=1000, precision=0, sort=P.by_measure("_Measures", "Chosen Cost"))])
    # ------------------------------------------------ 2 People
    k, g = frame()
    out["PagePeople"] = ("People", k, k.shell("Headline People", "Footer", nav_width=NAV) + controls(k) + [
        k.card("kpis", g.at("cards", 0, 12), [("Under New Floor", "Paid under the new floor today", "Ref Under Floor"), ("People With Rise", "Get a rise, your choice", "Ref With Rise"), ("On Lowest Pay", "On the lowest pay afterwards", "Ref Lowest"), ("Senior Step Chosen", "Senior operator over operator", "Ref Senior")],
               "Four figures: people under the new floor, people who get a rise, people on the lowest pay afterwards, and the pay step from operator to senior operator."),
        departments(k, "slDept", g.at("main", 0, 2)),
        k.chart("bands", "clusteredColumnChart", g.at("main", 2, 6), k.col("Pay Band", "Pay Band", "Basic pay from, RM"), [k.m("Band People Now", "Today"), k.m("Band People After", "Your choice")], ("text", "The pay ladder today and after"), "Sub Bands", "Column chart of people by pay band, today and under your choice.", colours=["ink_3", "anchor"], legend=True, labels=True, sort=P.by_column("Pay Band", "Pay Band")),
        k.matrix("steps", g.at("main", 8, 4, split=(0, [152, None])), [k.col("Pay Step", "Step", " ")], [k.col("Ladder View", "View")], [k.m("Pay Step Up", "Step")], ("text", "What is left of the steps"), ("text", "Difference in middle basic pay, RM a month"), "Table of the pay steps between jobs: today, with the floor alone and under your choice.", total=False, sort=P.by_column("Pay Step", "Step")),
        k.chart("lowest", "clusteredBarChart", g.at("main", 8, 4, split=(1, [152, None])), k.col("Ladder View", "View"), [k.m("Lowest Pay By View", "People")], ("text", "People on the lowest pay"), None, "Bar chart of people on the lowest pay today, with the floor alone and under your choice.", colours=["anchor"], labels=True, sort=P.by_column("Ladder View", "View"))])
    # ------------------------------------------------ 3 Last time
    k, g = frame(0)
    out["PageLast"] = ("Last time", k, k.shell("Headline Last", "Footer Wages", nav_width=NAV) + [
        k.card("kpis", g.at("cards", 0, 12), [("Rise At Bottom", "Rise at the 10% level", "Ref Bottom"), ("Rise At Second", "Rise at the 20% level", "Ref Second"), ("Rise At Middle", "Rise in the middle", "Ref Middle"), ("Share Under New Floor", "Paid under the new floor now", "Ref Share Under")],
               "Four figures: pay rise at the 10% level, at the 20% level and in the middle after the last minimum wage rise, and the share of employees now paid under the new floor."),
        k.chart("levels", "clusteredColumnChart", g.at("main", 0, 7), k.col("Pay Level", "Pay Level"), [k.m("Rise Before", "Year before"), k.m("Rise After", "Year after")], ("text", "Pay rise at each level of the pay ladder"), "Sub Last", "Column chart of the pay rise at nine pay levels in the year before and the year after the last minimum wage rise.", colours=["ink_3", "anchor"], legend=True, labels=True, sort=P.by_column("Pay Level", "Pay Level")),
        k.chart("months", "lineChart", g.at("main", 7, 5), k.col("Wage Level", "Month"), [k.m("Minimum Wage In Force", "Minimum wage"), k.m("Pay At 10", "10% level"), k.m("Pay At 20", "20% level"), k.m("Pay At 30", "30% level")], ("text", "The lowest level sits on the minimum wage"), ("text", "RM a month, Malaysian employees"), "Line chart of the minimum wage and monthly pay at the 10%, 20% and 30% levels.", colours=["ink", "anchor", "accent", "ink_3"], dash=[0], legend=True, value_axis=True, units=1, precision=0, sort=P.by_column("Wage Level", "Month"))])
    # ------------------------------------------------ 4 Choices
    k, g = frame()
    out["PageChoices"] = ("Choices", k, k.shell("Headline Choices", "Footer", nav_width=NAV) + controls(k) + [
        k.card("kpis", g.at("cards", 0, 12), [("Chosen Cost", "Your choice, a full year", "Ref Chosen"), ("Cost In 2027", "Your choice in 2027", "Ref 2027"), ("Share of Sales", "Price rise that would cover it", "Ref Sales"), ("Share of Overtime", "The same as this much overtime", "Ref Overtime")],
               "Four figures: yearly cost of your choice, cost in 2027, price rise that would cover it, and the cost as a share of overtime paid today.", units={"Chosen Cost": 1000000, "Cost In 2027": 1000000}, precision=2),
        k.chart("curve", "lineChart", g.at("main", 0, 5), k.col("Floor Step", "Floor Step", "New floor, RM a month"), [k.m("Floor Only At Step", "Floor only"), k.m("Chosen At Step", "Keep part of the gap"), k.m("Same Rise At Step", "Same rise up to the limit")], ("text", "Cost at each level of the floor"), "Sub Curve", "Line chart of the yearly cost of three choices by level of the floor.", colours=["ink_3", "anchor", "accent"], legend=True, value_axis=True, units=1000000, precision=1, sort=P.by_column("Floor Step", "Floor Step")),
        k.table("choices", g.at("main", 5, 7, split=(0, [152, None])), [k.col("Choice", "Choice"), k.m("Year Cost", "A year"), k.m("Share of Payroll", "Of payroll"), k.m("People With Rise", "Get a rise"), k.m("On Lowest Pay", "On lowest pay"), k.m("Senior Step Choice", "Senior over operator")], ("text", "Three answers side by side"), ("text", "Senior over operator: difference in middle basic pay"), "Table of three choices: yearly cost, share of payroll, people with a rise, people on the lowest pay and the step from operator to senior operator.", sort=P.by_column("Choice", "Choice")),
        k.chart("gapsteps", "clusteredColumnChart", g.at("main", 5, 7, split=(1, [152, None])), k.col("Gap Step", "Gap Step", "Share of the gap kept, %"), [k.m("Gap Cost At Step", "Added cost")], ("text", "What keeping more of the gap costs"), "Sub Gap Steps", "Column chart of the added yearly cost by share of the pay gap kept.", colours=["anchor"], labels=True, units=1000, precision=0, sort=P.by_column("Gap Step", "Gap Step"))])
    # ------------------------------------------------ 5 Guide
    k = K(header=48); g = k.grid; g.row("top", 168); g.row("low", None, section=False)
    out["PageGuide"] = ("Guide", k, k.shell(("text", "Weekend Project 2 of 10. How to read this report, and what it assumes"), "Footer", nav_width=NAV) + [
        k.table("pages", g.at("top", 0, 12), [k.col("Guide Page", "Page"), k.col("Guide Page", "Question", "Question it answers"), k.col("Guide Page", "How to use it")], ("text", "Pages"), None, "Table of the pages and the question each one answers.", sort=P.by_column("Guide Page", "Page")),
        k.table("words", g.at("low", 0, 6), [k.col("Word", "Term"), k.col("Word", "Meaning")], ("text", "Words"), None, "Table of terms and what they mean.", sort=P.by_column("Word", "Term")),
        k.table("assume", g.at("low", 6, 6), [k.col("Assumption", "Assumption"), k.col("Assumption", "Used"), k.col("Assumption", "Basis")], ("text", "What the figures assume"), None, "Table of the assumptions and their basis.", sort=P.by_column("Assumption", "Assumption"))])
    return out
