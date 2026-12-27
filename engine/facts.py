"""Facts of the report, counted again in plain Python from the payroll file and the official wage table. Shares no code with the model.
python3 facts.py ../data ../checks/facts.json"""
import csv, json, statistics as st, sys
D, F = sys.argv[1], []
def add(i, dax, v, tol=1e-6): F.append({"id": i, "dax": dax, "value": round(float(v), 6), "tol": tol, "source": "facts.py"})
W = [(r["Department"], r["Job"], r["Worker Type"], int(r["Basic Pay"]), int(r["Fixed Allowance"]), int(r["Overtime Hours"])) for r in csv.DictReader(open(D + "/worker.csv"))]
def half_up(v): return int(v + .5 + 1e-9)
def rise(choice, pay, floor, keep, limit):
    need = max(0, floor - pay)
    if choice == "Floor only": return need
    if choice == "Same rise for everyone up to the limit": return max(need, floor - 1700 if pay <= limit else 0)
    if pay >= limit: extra = 0
    else: extra = keep / 100 * (floor - 1700) * min(1, (limit - pay) / (limit - 1700))
    return half_up(max(need, extra))
def year(w, r):
    """What a rise of r a month costs in a year, bill by bill: twelve payslips and one bonus."""
    d, j, kind, pay, allow, hours = w; my = kind == "Malaysian"
    ot = r / 208 * 1.5 * hours; month = r + ot
    contrib = 12 * (r * (.13 if my else .02) + month * (.0175 + (.002 if my else 0)) + (r * .01 if my else 0)) + r * (.13 if my else .02)
    return 12 * r, 12 * ot, r, contrib
def now(w):
    d, j, kind, pay, allow, hours = w; my = kind == "Malaysian"; g = pay + allow; ot = g / 208 * 1.5 * hours; ep = (.12 if g > 5000 else .13) if my else .02
    return 12 * (g + ot) + pay + (12 * g + pay) * ep + 12 * min(6000, g + ot) * (.0175 + (.002 if my else 0)) + (12 * g * .01 if my else 0)
C = ["Floor only", "Keep part of the gap", "Same rise for everyone up to the limit"]
def bill(choice, floor, keep, limit, dep=None):
    p = [year(w, rise(choice, w[3], floor, keep, limit)) for w in W if dep in (None, w[0])]; return [sum(x[i] for x in p) for i in range(4)]
add("people", "[People]", len(W)); add("payroll", "[Payroll Now]", sum(map(now, W)), .5); add("overtime now", "[Overtime Now]", sum((w[3] + w[4]) / 208 * 1.5 * w[5] * 12 for w in W), .5)
middle = lambda job, ch, *a: st.median([w[3] + (rise(ch, w[3], *a) if ch else 0) for w in W if w[1] == job])
for fl, ke, li in ((2000, 50, 2600), (2000, 0, 2600), (2000, 100, 3000), (1850, 50, 2600), (2300, 70, 2500), (2500, 100, 2200), (1700, 50, 2600), (2000, 30, 4000)):
    f = f"'New Floor'[New Floor] = {fl}, 'Gap Kept'[Gap Kept] = {ke}, 'Pay Limit'[Pay Limit] = {li}"; t = f"{fl}/{ke}/{li} "; a = (fl, ke, li)
    for ch in C:
        g = f"{f}, Choice[Choice] = \"{ch}\""; new = [w[3] + rise(ch, w[3], *a) for w in W]
        add(t + ch + " cost", f"CALCULATE ( [Year Cost], {g} )", sum(bill(ch, *a)), .5); add(t + ch + " rises", f"CALCULATE ( [People With Rise], {g} )", sum(n > w[3] for n, w in zip(new, W))); add(t + ch + " lowest", f"CALCULATE ( [On Lowest Pay], {g} )", sum(n <= fl for n in new))
        add(t + ch + " senior step", f"CALCULATE ( [Senior Step Choice], {g} )", middle("Senior operator", ch, *a) - middle("Operator", ch, *a))
    b = bill(C[1], *a); b0 = bill(C[0], *a)
    for part, v in zip(("Floor", "Gap", "Overtime", "Bonus", "Contributions"), (b0[0], b[0] - b0[0], b[1], b[2], b[3])): add(t + part, f"CALCULATE ( [Bill Part Cost], {f}, 'Bill Part'[Role] = \"{part}\" ) + 0", v, .5)
    add(t + "gap cost", f"CALCULATE ( [Gap Cost], {f} )", sum(b) - sum(b0), .5); add(t + "2027", f"CALCULATE ( [Cost In 2027], {f} )", sum(b) * 7 / 12, .5)
    add(t + "under floor", f"CALCULATE ( [Under New Floor], {f} )", sum(w[3] < fl for w in W))
    if b[0]: add(t + "one ringgit", f"CALCULATE ( [Cost of One Ringgit], {f} )", sum(b) / (b[0] / 12), 1e-4)
A = (2000, 50, 2600); g = "'New Floor'[New Floor] = 2000, 'Gap Kept'[Gap Kept] = 50, 'Pay Limit'[Pay Limit] = 2600"
for d in sorted({w[0] for w in W}): add(f"dept {d}", f"CALCULATE ( [Chosen Cost], {g}, Worker[Department] = \"{d}\" )", sum(bill(C[1], *A, d)), .5); add(f"dept {d} lowest", f"CALCULATE ( [On Lowest Pay], {g}, Worker[Department] = \"{d}\" )", sum(w[0] == d and w[3] + rise(C[1], w[3], *A) <= 2000 for w in W))
for lo in range(1700, 2700, 100):
    hi = lo + 100 if lo < 2600 else 10 ** 6; q = f"'Pay Band'[From RM] = {lo}"
    add(f"band {lo} now", f"CALCULATE ( [Band People Now], {q} )", sum(lo <= w[3] < hi for w in W)); add(f"band {lo} after", f"CALCULATE ( [Band People After], {g}, {q} )", sum(lo <= w[3] + rise(C[1], w[3], *A) < hi for w in W))
for i, (u, l) in enumerate((("Senior operator", "Operator"), ("Line leader", "Senior operator"), ("Supervisor", "Line leader")), 1):
    for v, ch in ((1, None), (2, C[0]), (3, C[1])): add(f"step {i} view {v}", f"CALCULATE ( [Pay Step Up], {g}, 'Pay Step'[Step Order] = {i}, 'Ladder View'[View Order] = {v} )", middle(u, ch, *A) - middle(l, ch, *A))
for v, ch in ((1, None), (2, C[0]), (3, C[1])): add(f"lowest view {v}", f"CALCULATE ( [Lowest Pay By View], {g}, 'Ladder View'[View Order] = {v} )", sum(w[3] + (rise(ch, w[3], *A) if ch else 0) <= (2000 if ch else 1700) for w in W))
for fl in (1700, 1900, 2000, 2300, 2500):
    for m_, ch in zip(("Floor Only At Step", "Chosen At Step", "Same Rise At Step"), C): add(f"curve {fl} {m_}", f"CALCULATE ( [{m_}], 'Floor Step'[Floor Step] = {fl} )", sum(bill(ch, fl, 50, 2600)), .5)
for s_ in (20, 60, 100): add(f"gap step {s_}", f"CALCULATE ( [Gap Cost At Step], 'Gap Step'[Gap Step] = {s_} )", sum(bill(C[1], 2000, s_, 2600)) - sum(bill(C[0], 2000, s_, 2600)), .5)
add("share of sales", "[Share of Sales]", sum(bill(C[1], *A)) / 250e6); add("share of overtime", "[Share of Overtime]", sum(bill(C[1], *A)) / sum((w[3] + w[4]) / 208 * 1.5 * w[5] * 12 for w in W))
# real wages
T = {r["date"][:7]: r for r in csv.DictReader(open(D + "/formal_wages_percentile.csv"))}
def avg(k, y): return st.mean(int(T[f"{y + (m > 11)}-{(m % 12) + 1:02d}"][f"p{k}"]) for m in range(1, 13))
B, A_ = {}, {}
for k in range(10, 100, 10):
    B[k] = avg(k, 2024) / avg(k, 2023) - 1; A_[k] = avg(k, 2025) / avg(k, 2024) - 1
    add(f"rise before {k}", f"CALCULATE ( [Rise Before], 'Pay Level'[Level] = {k} )", B[k]); add(f"rise after {k}", f"CALCULATE ( [Rise After], 'Pay Level'[Level] = {k} )", A_[k])
add("highest lifted", "[Highest Level Lifted]", max(k for k in B if A_[k] > B[k])); add("bottom", "[Rise At Bottom]", A_[10]); add("second", "[Rise At Second]", A_[20]); add("middle", "[Rise At Middle]", A_[50])
last = T[max(T)]; add("latest p10", f"CALCULATE ( [Pay At 10], 'Wage Level'[Month] = DATE ( {max(T)[:4]}, {int(max(T)[5:])}, 1 ) )", int(last["p10"])); add("latest p30", f"CALCULATE ( [Pay At 30], 'Wage Level'[Month] = DATE ( {max(T)[:4]}, {int(max(T)[5:])}, 1 ) )", int(last["p30"]))
for fl in (1850, 2000, 2300):
    lo = max(k for k in range(10, 100, 10) if int(last[f"p{k}"]) < fl); a, b = int(last[f"p{lo}"]), int(last[f"p{lo + 10}"]); add(f"share under {fl}", f"CALCULATE ( [Share Under New Floor], 'New Floor'[New Floor] = {fl} )", (lo + 10 * (fl - a) / (b - a)) / 100)
json.dump({"facts": F, "outcomes": {}}, open(sys.argv[2], "w"), indent=1); print(len(F), "facts"); print({x["id"]: x["value"] for x in F if x["id"].startswith("2000/50/2600") or "share" in x["id"] or "step" in x["id"][:5] or x["id"].startswith("rise")})
