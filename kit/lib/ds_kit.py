"""ds_kit.py - Power BI visuals that take their look from the design system (kit/design_system/).

A visual written here carries its data, its words and the name of its style preset. Fonts, sizes, colours, padding and
box come from the theme that build_theme.py made. The few things a theme cannot set on a card (outline, accent bar,
layout, value colour) are written here from the same tokens. Positions come from Grid, so every edge is on the 8 px
grid and every gap is the profile's gap (between visuals) or twice that (between sections).

    K = Kit("ink", "board", table="_Measures")            # ink is the house default; None takes it
    g = K.grid
    g.row("cards", 104); g.row("main", None)                       # None takes the height that is left
    K.card("kpi", g.at("cards", 0, 12), [("Cost YTD", "Cost this year", "Ref Cost")], alt="...")
    K.chart("trend", "lineChart", g.at("main", 0, 8), K.col("Date", "Month"), [K.m("Cost")], "Title Trend", "Sub Trend", alt="...")
    K.write_page(report_dir, "PageBoard", "Board", K.shell("Headline Board", "Footer") + [...])

pbir_kit.py stays the kit for reports without a design-system theme and for editing older ones.
"""
import json
import os
import shutil
import sys
import uuid

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "design_system"))
import build_theme as T  # noqa: E402
import pbir_kit as P  # noqa: E402

b, num, lng, s, color, SCHEMA = P.b, P.num, P.lng, P.s, P.color, P.SCHEMA
NS = uuid.UUID("d5d5d5d5-2026-5122-8d5d-26122026d5d5")


def _line(pt):
    """Height in px of one line of Segoe UI at pt points."""
    return pt * 4 / 3 * 1.33


def card_need(t):
    """(px for the name and the figure, px for the reference line). Read off Desktop captures, 2026-12-26."""
    return _line(t["size"]["body"]) + _line(t["size"]["figure"]) + 4, 6 + _line(t["size"]["body"])


def card_height(t):
    """Lowest card that shows the name, the figure and the reference line in full."""
    top, ref = card_need(t)
    return round(top + ref + 2 * t["padding"])


def card_split(t, height):
    """calloutSize in %: Power BI measures it on the whole card, padding included. The reference line keeps what it needs, the figure gets the rest."""
    return int(100 * (height - 2 * t["padding"] - card_need(t)[1]) / height)


class Grid:
    """12 columns on the profile's margins; rows are declared once, top to bottom."""

    def __init__(self, t, width=1280, height=720, header=None):
        self.t, self.w, self.h = t, width, height
        self.header = header if header is not None else t["header_px"]
        self.inner = width - 2 * t["margin"]
        self.rows, self.order = {}, []

    def row(self, name, height, section=True):
        """section=True puts the double gap above the row; False keeps it in the same group (single gap)."""
        if height is not None and height % 8:
            raise ValueError(f"row {name}: height {height} is off the 8 px grid")
        self.order.append([name, height, section])
        self._solve()

    def _solve(self):
        m, g = self.t["margin"], self.t["gap"]
        top, bottom = m + self.header, self.h - m - self.t["footer_px"] - g
        gaps = sum(2 * g if sec else g for i, (_, _, sec) in enumerate(self.order) if i) + g
        fixed = sum(h for _, h, _ in self.order if h)
        free = [r for r in self.order if r[1] is None]
        left = bottom - top - gaps - fixed
        each = (left // max(1, len(free))) // 8 * 8
        y = top + g
        self.rows = {}
        for i, (n, h, sec) in enumerate(self.order):
            if i:
                y += 2 * g if sec else g
            hh = h if h is not None else each
            self.rows[n] = (y, hh)
            y += hh
        self.overflow = y - bottom

    def x(self, col):
        return self.t["margin"] + round(col * (self.inner + self.t["gap"]) / 12 / 8) * 8

    def at(self, row, col, span, split=None):
        """split=(i, n): the i-th of n equal visuals stacked in the row, one gap apart. split=(i, [248, None]): given heights, None takes the rest."""
        if self.overflow > 0:
            raise ValueError(f"rows need {self.overflow} px more than the page has")
        y, h = self.rows[row]
        x0, x1 = self.x(col), self.x(col + span) - self.t["gap"]
        if split:
            i, n = split
            g = self.t["gap"]
            hs = list(n) if isinstance(n, (list, tuple)) else [(h - g * (n - 1)) // n // 8 * 8] * (n - 1) + [None]
            hs = [z if z is not None else h - g * (len(hs) - 1) - sum(v for v in hs if v is not None) for z in hs]
            y, h = y + sum(hs[:i]) + g * i, hs[i]
        return x0, y, x1 - x0, h


class Kit:
    def __init__(self, palette, profile, table="_Measures", status="green_red", header=None, base_profile=None):
        self.ds = T.load()
        palette = palette or self.ds["default"]["palette"]        # None takes the house default
        self.t = T.resolve(self.ds, palette, profile, status)
        self.palette, self.profile, self.status, self.mt = palette, profile, status, table
        self.base = base_profile or profile
        self.grid = Grid(self.t, header=header)
        self.z = 0

    # ---- fields
    def m(self, name, label=None, table=None):
        return P.measure(table or self.mt, name, label)

    def col(self, table, name, label=None):
        return P.column(table, name, label)

    def mx(self, name):
        return P.mtext(self.mt, name)

    def words(self, t):
        """A title: a measure name, or ("text", "...") for words that never change (DAX house style: no measure for fixed text)."""
        return s(t[1]) if isinstance(t, tuple) else self.mx(t)

    def by_measure(self, name):
        return {"solid": {"color": {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": self.mt}}, "Property": name}}}}}

    # ---- one visual
    def _v(self, name, vtype, box, query=None, objects=None, title=None, sub=None, alt="", extra=None, preset=True, filters=None):
        x, y, w, h = box
        self.z += 1
        c = {}
        if preset:
            c["stylePreset"] = [{"properties": {"name": s(self.t["preset"])}}]
        if title:
            c["title"] = [{"properties": {"show": b(True), "text": self.words(title)}}]
        if sub:
            c["subTitle"] = [{"properties": {"show": b(True), "text": self.words(sub)}}]
        c["general"] = [{"properties": {"altText": s(alt)}}]
        c.update(extra or {})
        v = {"$schema": SCHEMA["visual"], "name": name, "position": P.pos(x, y, w, h, self.z, self.z),
             "visual": {"visualType": vtype, "visualContainerObjects": c}}
        if query:
            v["visual"]["query"] = query
        if objects:
            v["visual"]["objects"] = objects
        if vtype not in ("tableEx", "textbox", "shape"):
            v["visual"]["drillFilterOtherVisuals"] = True
        if filters:
            v["filterConfig"] = {"filters": filters}
        return v

    # ---- page frame: headline top left, navigation top right, footer. Same place in every profile.
    def shell(self, headline, footer, nav_width=440, headline_width=None):
        g, t = self.grid, self.t
        nav_x = g.x(12) - t["gap"] - nav_width
        head_w = headline_width or (nav_x - 2 * t["gap"] - t["margin"]) // 8 * 8
        return [self.text("headline", (t["margin"], t["margin"], head_w, g.header), headline, "headline", strong=True, alt="Headline of the page, from the data."),
                self.nav("nav", (nav_x, t["margin"], nav_width, t["nav_px"])),
                self.text("footer", (t["margin"], g.h - t["margin"] - t["footer_px"], g.inner, t["footer_px"]), footer, "note", colour="ink_2", alt="Source and date.")]

    def text(self, name, box, measure, role="body", strong=False, colour="ink", alt="Text from the data."):
        """A line of text from a measure: a transparent shape whose title is the measure."""
        t = self.t
        extra = {"title": [{"properties": {"show": b(True), "text": self.words(measure), "titleWrap": b(True), "fontSize": num(t["size"][role]),
                                           "fontFamily": s(t["strong"] if strong else t["text"]), "bold": b(False), "fontColor": color(t[colour])}}],
                 "padding": [{"properties": {k: num(0) for k in ("top", "bottom", "left", "right")}}]}
        objs = {"shape": [{"properties": {"tileShape": s("rectangle")}}], "fill": [{"properties": {"show": b(False)}}], "outline": [{"properties": {"show": b(False)}}]}
        return self._v(name, "shape", box, objects=objs, alt=alt, extra=extra)

    def nav(self, name, box):
        t = self.t
        sel = lambda i: {"id": i}
        ground = color(t["page"])
        o = {"pages": [{"properties": {"showHiddenPages": b(False)}}],
             "shape": [{"properties": {"tileShape": s("rectangle")}, "selector": sel("default")}],
             "text": [{"properties": {"fontSize": num(t["size"]["note"]), "fontFamily": s(t["text"]), "fontColor": color(c)}, "selector": sel(i)}
                      for i, c in (("default", t["ink_2"]), ("selected", t["anchor"]), ("hover", t["ink"]))],
             "fill": [{"properties": {"fillColor": ground}, "selector": sel(i)} for i in ("default", "selected", "hover")],
             "outline": [{"properties": {"show": b(False), "lineColor": ground, "transparency": num(100), "weight": num(0)}, "selector": sel(i)} for i in ("default", "selected", "hover")],
             "accentBar": [{"properties": {"show": b(True), "position": s("Bottom"), "color": color(t["anchor"]), "width": num(2)}, "selector": sel("selected")}]}
        v = self._v(name, "pageNavigator", box, objects=o, alt="Page navigation", preset=False,
                    extra={"background": [{"properties": {"show": b(False)}}], "padding": [{"properties": {k: num(0) for k in ("top", "bottom", "left", "right")}}]})   # a boxed profile's padding cut the labels
        v["howCreated"] = "InsertVisualButton"
        return v

    # ---- cards: every figure names its reference (target, plan or last year) - the mieruka rule
    def card(self, name, box, figures, alt, value_colour=None, columns=None, units=None, precision=1):
        """figures: (measure, label, reference text measure[, colour measure]). The reference is not optional.
        units: {measure: 1000000}. Desktop ignores scaling commas in a format string, so large figures use display units."""
        t, tb = self.t, self.mt
        for f in figures:
            if len(f) < 3 or not f[2]:
                raise ValueError(f"card {name}: {f[0]} has no reference. Give the target, the plan or last year (rule DS_KPI_NO_REFERENCE)")
        d = {"id": "default"}
        need = card_height(t)
        if box[3] < need:
            raise ValueError(f"card {name}: {box[3]} px is too low; name, figure and reference need {need} px at these text sizes (use card_px)")
        boxed = t["container"] != "none"
        o = {"layout": [{"properties": {"style": s("Cards"), "backgroundShow": b(False), "rectangleRoundedCurve": lng(t["radius"]),
                                        "columnCount": lng(columns or len(figures)), "rowCount": lng(1), "maxTiles": lng(len(figures)),
                                        **{k: lng(0) for k in ("topOuterMargin", "bottomOuterMargin", "leftOuterMargin", "rightOuterMargin")}}, "selector": d},
                        # These two work only in an entry WITHOUT a selector (Desktop probe, 2026-12-26). With one they are ignored: the figure
                        # gets half the card, so the name above it and the foot of the number are cut off.
                        {"properties": {"calloutSize": num(card_split(t, box[3])), "cellPadding": lng(t["gap"])}}],
             "fillCustom": [{"properties": {"show": b(boxed), "fillColor": color(t["card"] if boxed else t["page"]), "transparency": num(0 if boxed else 100)}, "selector": d}],
             "padding": [{"properties": {"paddingSelection": s("Custom"), "paddingIndividual": b(True), **{k: lng(t["padding"]) for k in ("leftMargin", "rightMargin", "topMargin", "bottomMargin")}}, "selector": d}],
             "outline": [{"properties": {"show": b(t["container"] == "line"), "lineColor": color(t["line"]), "weight": num(1)}, "selector": d}],
             "accentBar": [{"properties": {"show": b(False)}, "selector": d}], "divider": [{"properties": {"show": b(False)}, "selector": d}],
             "value": [{"properties": {"fontColor": color(value_colour or t["ink"]), "fontSize": num(t["size"]["figure"]), "fontFamily": s(t["strong"]), "bold": b(False),
                                       "labelDisplayUnits": num(1), "horizontalAlignment": s("left")}, "selector": d}],
             "label": [{"properties": {"show": b(True), "position": s("aboveValue"), "fontSize": num(t["size"]["body"]), "fontFamily": s(t["text"]), "fontColor": color(t["ink_2"]),
                                       "horizontalAlignment": s("left"), "textWrap": b(True)}, "selector": d}],
             "cardCalloutArea": [{"properties": {"paddingUniform": lng(0), "show": b(False)}}],
             "referenceLabel": [{"properties": {"paddingUniform": lng(0), "backgroundShow": b(False)}, "selector": d}],
             "referenceLabelLayout": [{"properties": {"horizontalAlignment": s("left"), "labelSpace": num(2), "position": s("below")}, "selector": d}],
             "referenceLabelTitle": [], "referenceLabelValue": [{"properties": {"valueFontSize": num(t["size"]["body"]), "valueFontFamily": s(t["text"]), "valueFontColor": color(t["ink_2"])}, "selector": d}]}
        for f in figures:
            q = f"{tb}.{f[0]}"
            o["referenceLabel"].append({"properties": {"value": self.mx(f[2])}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 0}}], "metadata": q,
                                                                                            "id": f"field-{uuid.uuid5(NS, name + q)}", "order": 0}})
            o["referenceLabelTitle"].append({"properties": {"show": b(False)}, "selector": {"metadata": q}})
            ref = {"show": b(True), "valueFontSize": num(t["size"]["body"]), "valueFontFamily": s(t["text"]), "valueFontColor": color(t["ink_2"]), "textWrap": b(True)}
            if (units or {}).get(f[0]):
                o["value"].append({"properties": {"labelDisplayUnits": num(units[f[0]]), "labelPrecision": lng(precision)}, "selector": {"metadata": q}})
            if len(f) > 3 and f[3]:
                ref["valueFontColor"] = self.by_measure(f[3])
            o["referenceLabelValue"].append({"properties": ref, "selector": {"metadata": q}})
        q = {"queryState": {"Data": {"projections": [self.m(f[0], f[1]) for f in figures]}}, "sortDefinition": {"isDefaultSort": True}}
        return self._v(name, "cardVisual", box, q, o, alt=alt, extra={"background": [{"properties": {"show": b(False)}}], "border": [{"properties": {"show": b(False)}}],
                                                                     "padding": [{"properties": {k: num(0) for k in ("top", "bottom", "left", "right")}}]})

    # ---- charts
    def chart(self, name, vtype, box, cat, ys, title, sub=None, alt="", colours=None, sort=None, legend=False, labels=False, value_axis=False,
              colour_by=None, series=None, small=None, small_grid=None, units=None, line_ends=False, dash=None, filters=None, precision=None):
        """colours: token names or hex, one per measure. colour_by: a colour measure for the bars (status). small: small-multiples column."""
        t = self.t
        cl = lambda c: color(t.get(c, c))
        q = {"queryState": {"Category": {"projections": [cat]}, "Y": {"projections": ys}}, "sortDefinition": sort or {"isDefaultSort": True}}
        if series:
            q["queryState"]["Series"] = {"projections": [series]}
        if small:
            q["queryState"]["Rows"] = {"projections": [small]}
        va = {"show": b(value_axis), "gridlineShow": b(False)}
        lab = {"show": b(labels)}
        if "bar" in vtype.lower() or "column" in vtype.lower():
            lab["labelPosition"] = s("OutsideEnd")               # Auto put dark text on a dark bar (sample render, 2026-12-26)
        if units:
            va["labelDisplayUnits"], lab["labelDisplayUnits"] = num(units), num(units)
            if precision is not None:
                va["labelPrecision"], lab["labelPrecision"] = lng(precision), lng(precision)
        if "bar" in vtype.lower() or "column" in vtype.lower():
            va["start"] = num(0) if not colour_by else None
            if va["start"] is None:
                del va["start"]
        o = {"valueAxis": [{"properties": va}], "labels": [{"properties": lab}], "legend": [{"properties": {"show": b(legend or (len(ys) > 1 and not line_ends))}}],
             "categoryAxis": [{"properties": {} if vtype == "waterfallChart" else {"gridlineShow": b(False)}}]}
        if vtype.startswith("clusteredBar") or vtype == "barChart":
            o["categoryAxis"][0]["properties"].update({"innerPadding": lng(40), "maxMarginFactor": lng(40), "preferredCategoryWidth": num(20)})
        if colour_by:
            o["dataPoint"] = [{"properties": {"fill": self.by_measure(colour_by)}, "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}]}}]
        elif colours:
            o["dataPoint"] = [{"properties": {"fill": cl(c)}, "selector": {"metadata": ys[i]["queryRef"]}} for i, c in enumerate(colours)]
        if dash is not None:
            o["lineStyles"] = [{"properties": {"lineStyle": s("dashed")}, "selector": {"metadata": ys[i]["queryRef"]}} for i in dash]
        if line_ends:
            o["seriesLabels"] = [{"properties": {"show": b(True), "textSize": num(t["size"]["axis"]), "seriesFontFamily": s(t["text"])}}]
        if small:
            o["smallMultiplesLayout"] = [{"properties": {"gridLineShow": b(False), **({"layoutType": s("custom"), "rowCount": lng(small_grid[0]), "columnCount": lng(small_grid[1])} if small_grid else {})}}]
        return self._v(name, vtype, box, q, o, title, sub, alt, filters=filters)

    # ---- tables
    def table(self, name, box, cols, title, sub=None, alt="", sort=None, text_colour=None, fill=None, total=False, filters=None, units=None, precision=1, words=()):
        """text_colour / fill: {measure shown: colour measure}. A status colour always comes from a measure."""
        o = {"total": [{"properties": {"totals": b(total)}}], "columnHeaders": [{"properties": {"columnAdjustment": s("growToFit")}}]}
        self._cf(o, text_colour, fill, units, precision)
        self._right(o, cols, words)
        return self._v(name, "tableEx", box, {"queryState": {"Values": {"projections": cols}}, "sortDefinition": sort or {"isDefaultSort": True}}, o, title, sub, alt, filters=filters)

    def matrix(self, name, box, rows, cols, values, title, sub=None, alt="", text_colour=None, fill=None, total=True, sort=None, units=None, precision=1, words=()):
        q = {"queryState": {"Rows": {"projections": rows}, "Values": {"projections": values}}, "sortDefinition": sort or {"isDefaultSort": True}}
        if cols:
            q["queryState"]["Columns"] = {"projections": cols}
        o = {"subTotals": [{"properties": {"rowSubtotals": b(total), "columnSubtotals": b(total)}}], "columnHeaders": [{"properties": {"columnAdjustment": s("growToFit")}}]}
        self._cf(o, text_colour, fill, units, precision)
        o["rowHeaders"] = [{"properties": {"outlineStyle": num(0), "alignment": s("Left")}}]
        if cols:
            o["columnHeaders"][0]["properties"]["alignment"] = s("Right")
        self._right(o, values, words)
        for r in rows:                                            # the corner header follows its own column, not the figures
            o.setdefault("columnFormatting", []).append({"properties": {"alignment": s("Left"), "styleHeader": b(True), "styleValues": b(True)}, "selector": {"metadata": r["queryRef"]}})
        return self._v(name, "pivotTable", box, q, o, title, sub, alt)

    def _right(self, o, fields, words):
        """Right-align a figure and its header. words: measures that return text and stay left."""
        for f in fields:
            name = f["queryRef"].split(".", 1)[1]
            if "Measure" in f["field"] and name not in words:
                o.setdefault("columnFormatting", []).append({"properties": {"alignment": s("Right"), "styleHeader": b(True), "styleValues": b(True), "styleTotal": b(True)}, "selector": {"metadata": f["queryRef"]}})

    def _cf(self, o, text_colour, fill, units=None, precision=1):
        for shown, u in (units or {}).items():
            o.setdefault("columnFormatting", []).append({"properties": {"labelDisplayUnits": num(u), "labelPrecision": lng(precision)}, "selector": {"metadata": f"{self.mt}.{shown}"}})
        for prop, mp in (("fontColor", text_colour), ("backColor", fill)):
            for shown, colour_measure in (mp or {}).items():
                o.setdefault("values", []).append({"properties": {prop: self.by_measure(colour_measure)},
                                                   "selector": {"data": [{"dataViewWildcard": {"matchingOption": 1}}], "metadata": f"{self.mt}.{shown}"}})

    def slicer(self, name, box, table, column, alt):
        return self._v(name, "slicer", box, {"queryState": {"Values": {"projections": [self.col(table, column)]}}},
                       {"data": [{"properties": {"mode": s("Dropdown")}}], "header": [{"properties": {"show": b(False)}}]}, alt=alt)

    # ---- files
    def write_page(self, report_dir, page, label, visuals):
        """page.json with its profile as an annotation (ds_profile), and one folder per visual."""
        d = os.path.join(report_dir, "definition", "pages", page)
        P.write_json(os.path.join(d, "page.json"), {"$schema": SCHEMA["page"], "name": page, "displayName": label, "displayOption": "FitToPage",
                     "height": self.grid.h, "width": self.grid.w,
                     "objects": {"background": [{"properties": {"color": color(self.t["page"]), "transparency": num(0)}}],
                                 "outspace": [{"properties": {"color": color(self.t["page"]), "transparency": num(0)}}]},
                     "annotations": [{"name": "ds_profile", "value": self.profile}]})
        for v in visuals:
            P.write_json(os.path.join(d, "visuals", v["name"], "visual.json"), v)

    def write_report(self, report_dir, model_path, pages, name):
        """report.json, theme, version, pages.json, definition.pbir, .platform and the .pbip beside the folder."""
        th = T.theme(self.ds, self.palette, self.base, self.status)
        T.write(th, os.path.join(report_dir, "StaticResources", "RegisteredResources"))
        D = os.path.join(report_dir, "definition")
        P.write_json(os.path.join(D, "report.json"), {"$schema": SCHEMA["report"], "themeCollection": {"customTheme": {
            "name": th["name"], "reportVersionAtImport": {"visual": "2.11.0", "report": "3.3.0", "page": "2.1.0"}, "type": "RegisteredResources"}},
            "objects": {"outspacePane": [{"properties": {"expanded": b(False)}}]},
            "resourcePackages": [{"name": "RegisteredResources", "type": "RegisteredResources", "items": [{"name": th["name"], "path": th["name"], "type": "CustomTheme"}]}],
            "settings": {"useStylableVisualContainerHeader": True, "defaultDrillFilterOtherVisuals": True, "useEnhancedTooltips": True}})
        P.write_json(os.path.join(D, "version.json"), {"$schema": SCHEMA["version"], "version": "2.0.0"})
        P.write_json(os.path.join(D, "pages", "pages.json"), {"$schema": SCHEMA["pages"], "pageOrder": pages, "activePageName": pages[0]})
        P.write_json(os.path.join(report_dir, "definition.pbir"), {"$schema": SCHEMA["pbir"], "version": "4.0", "datasetReference": {"byPath": {"path": model_path}}})
        P.write_json(os.path.join(report_dir, ".platform"), {"$schema": SCHEMA["platform"], "metadata": {"type": "Report", "displayName": name},
                     "config": {"version": "2.0", "logicalId": str(uuid.uuid5(NS, name))}})
        P.write_json(os.path.join(os.path.dirname(report_dir), name + ".pbip"), {"$schema": SCHEMA["pbip"], "version": "1.0",
                     "artifacts": [{"report": {"path": os.path.basename(report_dir)}}], "settings": {}})
        return th["name"]
