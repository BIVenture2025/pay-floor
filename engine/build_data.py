"""The made-up payroll. The same file every run. python3 build_data.py ../data"""
import csv, random, sys
import settings as S
R = random.Random(S.SEED); rows = []
for order, (job, n, lo, hi, shape, allow, ot, deps) in enumerate(S.JOBS, 1):
    for i in range(n):
        foreign = job == "Operator" and i < S.FOREIGN_OPERATORS
        dep = R.choices(list(deps), list(deps.values()))[0]
        pay = lo + (hi - lo) * R.random() ** shape
        if foreign: pay = lo + (hi - lo) * .35 * R.random() ** 2.6             # foreign operators sit close to the floor
        basic = round(pay / 10) * 10; hours = R.randint(*ot) + (8 if foreign else 0)
        rows.append([dep, job, order, "Foreign" if foreign else "Malaysian", basic, round(R.uniform(*allow) / 10) * 10, hours])
R.shuffle(rows)
with open(sys.argv[1] + "/worker.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["Worker", "Department", "Job", "Job Order", "Worker Type", "Basic Pay", "Fixed Allowance", "Overtime Hours"])
    w.writerows([i, *r] for i, r in enumerate(rows, 1))
print(len(rows), "workers, lowest basic pay", min(r[4] for r in rows))
