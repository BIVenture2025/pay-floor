#!/usr/bin/env python3
"""build_theme.py - one Power BI theme from design_system.json: a palette and a profile.

    python3 build_theme.py --profile finance --out <folder> [--palette pine] [--status blue_orange]     default palette: ink
    python3 build_theme.py --library <Themes folder>     the three library themes (every palette, Finance as base)
    python3 build_theme.py --selftest

The theme's base style ("*") is the chosen profile, so a visual added by hand in Desktop already looks right. The theme
also carries the other profiles as named style presets (Board, Finance, Desk, Operations, Story), so one page of a
report can use another profile. File name and internal name: DS_<Palette>_<Profile>.json; tools/ds_check.py reads the
palette and the profile back from that name.

REFUSES (exit 1) when a text colour is under 4.5:1 or a graphic colour under 3:1 on any ground it can sit on.
What a theme cannot set on the card visual (outline, accent bar, layout, value colour) is written by lib/ds_kit.py.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CARTESIAN = ["lineChart", "areaChart", "columnChart", "clusteredColumnChart", "barChart", "clusteredBarChart",
             "hundredPercentStackedBarChart", "hundredPercentStackedColumnChart", "lineClusteredColumnComboChart",
             "lineStackedColumnComboChart", "waterfallChart", "scatterChart"]
OTHER = ["cardVisual", "tableEx", "pivotTable", "slicer", "listSlicer", "advancedSlicerVisual", "textbox", "shape", "donutChart", "treemap",
         "gauge", "kpi", "azureMap", "decompositionTreeVisual"]


def load(path=None):
    with open(path or os.path.join(HERE, "design_system.json"), encoding="utf-8") as fh:
        return json.load(fh)


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    lo, hi = sorted((lum(a), lum(b)))
    return (hi + 0.05) / (lo + 0.05)


def resolve(ds, palette, profile, status="green_red"):
    """Every value a page of this palette and profile needs, in one flat dict."""
    p, f = ds["palettes"][palette], ds["profiles"][profile]
    n = ds["neutrals"][p["neutral"]]
    boxed = f["container"] != "none"
    t = {"palette": palette, "profile": profile, "preset": f["label"], "anchor": p["anchor"], "deep": p["anchor_deep"],
         "accent": p["accent"], "soft": p["soft"], "data": p["data"], **ds["status"][status],
         "ink": n["ink"], "ink_2": n["ink_2"], "ink_3": n["ink_3"], "line": n["line"],
         "page": n["page_tint"] if boxed else n["page_plain"], "surface": n["surface"] if boxed else n["page_plain"], "card": n["surface"],
         "text": ds["core"]["fonts"]["text"], "strong": ds["core"]["fonts"]["strong"], "line_px": ds["core"]["line_width_px"],
         "grid": ds["core"]["grid_px"], "size": f["type"]}
    t.update({k: f[k] for k in ("margin", "gap", "header_px", "card_px", "container", "radius", "padding", "row_padding", "visuals", "open_pct",
                                "formality", "density")})
    if status == "blue_orange":      # orange now means bad, so the one accent falls back to the deep anchor
        t["accent"] = t["deep"]
    t["footer_px"], t["nav_px"] = ds["core"]["footer_px"], ds["core"]["nav_px"]
    return t


def contrast_report(ds, palette, status="green_red"):
    """(name, colour, ground, ratio, needed) for every pair that can meet on a page."""
    out = []
    p, n = ds["palettes"][palette], ds["neutrals"][ds["palettes"][palette]["neutral"]]
    grounds = {n["page_plain"], n["page_tint"], n["surface"]}
    need = ds["core"]["contrast"]
    text = {"ink": n["ink"], "ink_2": n["ink_2"], "anchor": p["anchor"], "deep": p["anchor_deep"], "accent": p["accent"],
            **ds["status"][status]}
    graphic = {"ink_3": n["ink_3"], **{f"data-{i}": c for i, c in enumerate(p["data"], 1)}}
    for kind, group in (("text", text), ("graphic", graphic)):
        for name, col in group.items():
            for g in sorted(grounds):
                out.append((name, col, g, contrast(col, g), need[kind]))
    for name in ("anchor_deep", "anchor"):
        out.append((f"white on {name}", "#FFFFFF", p[name], contrast("#FFFFFF", p[name]), need["text"]))
    out.append(("ink on soft", n["ink"], p["soft"], contrast(n["ink"], p["soft"]), need["text"]))
    return out


C = lambda h: {"solid": {"color": h}}


def styles(t):
    """visualStyles objects of one profile, per visual type (theme encoding)."""
    s, f, b = t["size"], t["text"], t["strong"]
    box = {"none": [{"show": False}], "fill": [{"show": True, "color": C(t["surface"]), "transparency": 0}],
           "line": [{"show": True, "color": C(t["surface"]), "transparency": 0}]}[t["container"]]
    border = [{"show": True, "color": C(t["line"]), "radius": t["radius"], "width": 1}] if t["container"] == "line" else \
             [{"show": False, "color": C(t["line"]), "radius": t["radius"], "width": 1}]
    pad = t["padding"]
    base = {
        "background": box, "border": border, "dropShadow": [{"show": False}],
        "padding": [{"top": pad, "bottom": pad, "left": pad, "right": pad}],
        "title": [{"show": True, "titleWrap": True, "fontColor": C(t["ink"]), "fontSize": s["title"], "fontFamily": b, "bold": False, "alignment": "left"}],
        "subTitle": [{"titleWrap": True, "fontColor": C(t["ink_2"]), "fontSize": s["axis"], "fontFamily": f, "alignment": "left"}],
        "visualHeader": [{"show": True, "background": C(t["surface"]), "foreground": C(t["ink_2"]), "border": C(t["surface"])}],
        "visualTooltip": [{"background": C(t["ink"]), "titleFontColor": C("#FFFFFF"), "valueFontColor": C("#FFFFFF"), "fontFamily": f}],
        "spacing": [{"customizeSpacing": True, "spaceBelowTitle": 2, "spaceBelowSubTitle": 2, "spaceBelowTitleArea": 4}],
        "lockAspect": [{"show": False}]}
    ax = {"fontFamily": f, "fontSize": s["axis"], "labelColor": C(t["ink_2"]), "gridlineShow": False, "showAxisTitle": False,
          "titleColor": C(t["ink_2"]), "titleFontFamily": f, "titleFontSize": s["axis"]}
    cart = {"categoryAxis": [dict(ax)], "valueAxis": [dict(ax)],
            "legend": [{"position": "Top", "showTitle": False, "fontFamily": f, "fontSize": s["axis"], "labelColor": C(t["ink_2"])}],
            "labels": [{"fontFamily": f, "fontSize": s["axis"], "color": C(t["ink"])}],
            "subheader": [{"fontFamily": b, "fontSize": s["axis"], "bold": False, "fontColor": C(t["ink_2"]), "alignment": "left"}]}
    out = {}
    for v in CARTESIAN:
        o = {**base, **json.loads(json.dumps(cart))}
        o["spacing"] = [{**base["spacing"][0], "spaceBelowSubTitle": 6 if t["density"] == "dense" else 12}]   # air between the subtitle and the top axis label
        if v in ("lineChart", "areaChart"):
            o["lineStyles"] = [{"strokeWidth": t["line_px"], "showMarker": False, "strokeLineJoin": "round"}]
        if v == "scatterChart":
            del o["labels"]
        if v in ("waterfallChart", "scatterChart"):
            del o["subheader"]
        if v == "waterfallChart":
            del o["categoryAxis"][0]["gridlineShow"]
            o["sentimentColors"] = [{"increaseFill": C(t["good"]), "decreaseFill": C(t["bad"]), "totalFill": C(t["deep"])}]
        out[v] = o
    grid = {"gridVertical": False, "gridHorizontal": True, "gridHorizontalColor": C(t["line"]), "gridHorizontalWeight": 1,
            "outlineColor": C(t["line"]), "rowPadding": t["row_padding"]}
    cell = {"fontFamily": f, "fontSize": s["body"], "fontColorPrimary": C(t["ink"]), "fontColorSecondary": C(t["ink"]),
            "backColorPrimary": C(t["surface"]), "backColorSecondary": C(t["surface"])}
    head = {"fontFamily": b, "fontSize": s["body"], "fontColor": C(t["ink_2"]), "backColor": C(t["surface"]), "bold": False}
    tot = {"fontFamily": b, "fontSize": s["body"], "fontColor": C(t["ink"]), "backColor": C(t["surface"]), "bold": False}
    out["tableEx"] = {**base, "grid": [grid], "columnHeaders": [head], "values": [cell], "total": [tot]}
    out["pivotTable"] = {**base, "grid": [grid], "columnHeaders": [head], "values": [cell], "total": [tot],
                         "rowHeaders": [{"fontFamily": f, "fontSize": s["body"], "fontColor": C(t["ink"]), "backColor": C(t["surface"])}],
                         "columnTotal": [tot], "rowTotal": [tot]}
    out["cardVisual"] = {**base, "title": [{"show": False}], "visualHeader": [{"show": False}], "background": [{"show": False}], "border": [{"show": False}],
                         "value": [{"$id": "default", "fontFamily": b, "fontSize": s["figure"], "bold": False}],
                         "label": [{"$id": "default", "show": True, "fontFamily": f, "fontSize": s["body"], "position": "aboveValue"}]}
    del out["cardVisual"]["spacing"]
    del out["cardVisual"]["padding"]          # the card and the new slicers do not take it from a theme (official CLI)
    # no hover buttons: in the service they sit on top of the filter above and catch its click
    flat = {**base, "visualHeader": [{"show": False}], "background": [{"show": False}], "border": [{"show": False}], "padding": [{"top": 0, "bottom": 0, "left": 0, "right": 0}]}
    items = {"fontFamily": f, "textSize": s["body"], "fontColor": C(t["ink"]), "background": C(t["card"])}
    out["slicer"] = {**flat, "items": [items], "header": [{"show": False, "fontFamily": f, "textSize": s["body"], "fontColor": C(t["ink_2"])}]}
    for v in ("listSlicer", "advancedSlicerVisual", "textbox", "shape"):
        out[v] = dict(flat)
        if v in ("listSlicer", "advancedSlicerVisual"):
            del out[v]["padding"], out[v]["spacing"]
    for v in ("donutChart", "treemap", "gauge", "kpi", "azureMap", "decompositionTreeVisual"):
        out[v] = dict(base)
    return out


def theme(ds, palette, profile, status="green_red"):
    bad = [r for r in contrast_report(ds, palette, status) if r[3] < r[4]]
    if bad:
        raise ValueError("contrast too low: " + "; ".join(f"{n} {c} on {g} {r:.2f} (needs {q})" for n, c, g, r, q in bad))
    t = resolve(ds, palette, profile, status)
    s, vs = t["size"], {}
    for key in [profile] + [k for k in ds["profiles"] if k != profile]:
        tk = resolve(ds, palette, key, status)
        for vtype, objs in styles(tk).items():
            vs.setdefault(vtype, {})
            if key == profile:
                vs[vtype]["*"] = {**objs, "stylePreset": [{"name": ds["profiles"][key]["label"]}]}
            vs[vtype][ds["profiles"][key]["label"]] = objs
    wild = {k: v for k, v in styles(t)["donutChart"].items()}
    page = {"page": {"*": {"background": [{"color": C(t["page"]), "transparency": 0}], "outspace": [{"color": C(t["page"]), "transparency": 0}],
        "outspacePane": [{"backgroundColor": C(t["card"]), "foregroundColor": C(t["ink"]), "borderColor": C(t["line"]), "border": True,
                          "checkboxAndApplyColor": C(t["anchor"]), "inputBoxColor": C(t["card"])}],
        "filterCard": [{"$id": "Applied", "backgroundColor": C(t["soft"]), "foregroundColor": C(t["ink"])},
                       {"$id": "Available", "backgroundColor": C(t["card"]), "foregroundColor": C(t["ink"])}]}}}
    return {"name": f"DS_{ds['palettes'][palette]['label']}_{ds['profiles'][profile]['label']}.json",
            "dataColors": t["data"] + [t["ink_3"], t["line"]],
            "foreground": t["ink"], "foregroundNeutralSecondary": t["ink_2"], "foregroundNeutralTertiary": t["ink_3"],
            "background": t["card"], "backgroundLight": t["page"], "backgroundNeutral": t["line"], "tableAccent": t["anchor"],
            "good": t["good"], "neutral": t["ink_3"], "bad": t["bad"],
            "maximum": t["deep"], "center": t["anchor"], "minimum": t["soft"], "null": t["ink_3"], "hyperlink": t["anchor"],
            "textClasses": {"callout": {"fontFace": t["strong"], "fontSize": s["figure"], "color": t["ink"]},
                            "title": {"fontFace": t["strong"], "fontSize": s["title"], "color": t["ink"]},
                            "header": {"fontFace": t["strong"], "fontSize": s["title"], "color": t["ink"]},
                            "label": {"fontFace": t["text"], "fontSize": s["body"], "color": t["ink"]}},
            "visualStyles": {"*": {"*": wild}, **page, **vs}}


def write(th, folder, name=None):
    os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, name or th["name"])
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(th, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    with open(p, encoding="utf-8") as fh:
        json.load(fh)
    return p


def selftest():
    ds, n, bad = load(), 0, 0

    def ok(cond, label):
        nonlocal n, bad
        n += 1
        bad += not cond
        print(("  ok   " if cond else "  FAIL ") + label)
    for p in ds["palettes"]:
        for f in ds["profiles"]:
            th = theme(ds, p, f)
            lab = ds["profiles"][f]["label"]
            ok(all(lab in v and "*" in v for k, v in th["visualStyles"].items() if k not in ("*", "page")) and len(th["visualStyles"]) >= 25,
               f"{th['name']}: {len(th['visualStyles'])} types, base and preset {lab} present")
    for st in ds["status"]:
        for p in ds["palettes"]:
            r = contrast_report(ds, p, st)
            ok(len(r) >= 30 and all(x[3] >= x[4] for x in r), f"{p} with {st}: {len(r)} colour pairs pass, lowest text {min(x[3] for x in r if x[4] == 4.5):.2f}")
    weak = json.loads(json.dumps(ds))
    weak["status"]["green_red"]["good"] = "#2F9AAB"          # the good colour of the old default theme
    try:
        theme(weak, "indigo", "board")
        ok(False, "a weak good colour is refused")
    except ValueError as e:
        ok("good #2F9AAB" in str(e), "a weak good colour is refused, and named")
    for f, v in ds["profiles"].items():
        ok(all(v[k] % 8 == 0 for k in ("margin", "gap", "header_px", "card_px")) and len(set(v["type"].values())) <= 5, f"{f}: spacing on the 8 px grid, {len(set(v['type'].values()))} text sizes")
        ok(min(v["type"].values()) >= 9, f"{f}: smallest text {min(v['type'].values())} pt")
    print(f"{n - bad}/{n} controls pass")
    return 1 if bad else 0


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--palette", default=load()["default"]["palette"]); a.add_argument("--profile"); a.add_argument("--status", default="green_red")
    a.add_argument("--out", default="."); a.add_argument("--library"); a.add_argument("--selftest", action="store_true")
    x = a.parse_args()
    if x.selftest:
        return selftest()
    ds = load()
    todo = [(p, "finance", x.library) for p in ds["palettes"]] if x.library else [(x.palette, x.profile, x.out)]
    if not x.library and (x.palette not in ds["palettes"] or x.profile not in ds["profiles"]):
        print("palette:", ", ".join(ds["palettes"]), "| profile:", ", ".join(ds["profiles"]))
        return 2
    for p, f, o in todo:
        try:
            th = theme(ds, p, f, x.status)
        except ValueError as e:
            print("REFUSED", p, f, e)
            return 1
        print("wrote", write(th, o), f"({len(contrast_report(ds, p, x.status))} colour pairs checked, {len(th['visualStyles'])} visual types)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
