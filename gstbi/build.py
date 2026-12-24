"""Raw GSTN tables -> checks -> star schema CSVs -> SQLite -> dashboard. Run: python -m gstbi.build"""
import csv
import datetime as dt
import json
import pathlib
import sqlite3
import sys

from .checks import check_month
from .states import STATES

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, MODEL = ROOT / "data/raw", ROOT / "data/model"


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.reader(f))


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def load_raw(raw=RAW):
    months = {}
    for p in sorted(raw.glob("state_*.csv")):
        month = p.stem.split("_")[1]
        body = read(p)[1:]
        rows = {r[0]: tuple(map(int, r[1:4])) for r in body if r[0] != "Grand Total"}
        total = next(tuple(map(int, r[1:4])) for r in body if r[0] == "Grand Total")
        nat = {r[0]: (int(r[1]), int(r[2])) for r in read(raw / f"national_{month}.csv")[1:]}
        months[month] = (rows, total, nat)
    return months


def prior(month):
    return f"{int(month[:4]) - 1}{month[4:]}"


def date_table():
    d, out = dt.date(2025, 4, 1), []
    while d <= dt.date(2027, 3, 31):
        fy = d.year if d.month >= 4 else d.year - 1
        out.append((d.isoformat(), d.year, d.month, d.strftime("%b"), d.strftime("%b %Y"), d.year * 100 + d.month,
                    f"FY {fy}-{(fy + 1) % 100:02d}", (d.month - 4) % 12 + 1, f"Q{(d.month - 4) % 12 // 3 + 1}"))
        d += dt.timedelta(1)
    return out


def main():
    months = load_raw()
    checks = [c for m, (s, t, n) in months.items() for c in check_month(m, s, t, n)]
    failed = [c for c in checks if c["result"] == "FAIL"]
    if failed:
        for c in failed:
            print("FAIL", c["month"], c["check"], c["detail"])
        sys.exit("Build stopped: fix the raw data first.")

    MODEL.mkdir(exist_ok=True)
    fact_state, fact_nat = [], []
    for m, (rows, _, nat) in months.items():
        for i, mm in ((0, prior(m)), (1, m)):
            fact_state += [(f"{mm}-01", STATES[s][0], v[i]) for s, v in rows.items()]
            fact_nat += [(f"{mm}-01", k, v[i]) for k, v in nat.items()]
    fact_state.sort()
    fact_nat.sort()
    tables = {
        "fact_state_gst": (("date", "state_code", "gst_crore"), fact_state),
        "fact_national_gst": (("date", "metric", "amount_crore"), fact_nat),
        "dim_state": (("state_code", "state", "type", "region"), sorted((v[0], k, v[1], v[2]) for k, v in STATES.items())),
        "dim_date": (("date", "year", "month_no", "month", "month_year", "month_key", "fiscal_year", "fiscal_month_no",
                      "fiscal_quarter"), date_table()),
        "data_checks": (("month", "check", "result", "detail"), [tuple(c.values()) for c in checks]),
    }
    db = sqlite3.connect(":memory:")
    for name, (head, rows) in tables.items():
        write(MODEL / f"{name}.csv", head, rows)
        db.execute(f"CREATE TABLE {name} ({', '.join(head)})".replace("check,", '"check",'))
        db.executemany(f"INSERT INTO {name} VALUES ({','.join('?' * len(head))})", rows)
    db.executescript((ROOT / "sql/views.sql").read_text())

    def q(sql):
        cur = db.execute(sql)
        return [c[0] for c in cur.description], cur.fetchall()

    for view in ("state_yoy", "national_yoy", "review_list", "expected_results"):
        head, rows = q(f"SELECT * FROM {view}")
        write(MODEL / f"{view}.csv", head, rows)

    ms = list(months)
    data = {
        "months": ms,
        "states": [{"name": s, "code": v[0], "type": v[1], "region": v[2],
                    "p": [months[m][0][s][0] for m in ms], "c": [months[m][0][s][1] for m in ms]}
                   for s, v in STATES.items()],
        "national": {k: {"p": [months[m][2][k][0] for m in ms], "c": [months[m][2][k][1] for m in ms]}
                     for k in months[ms[0]][2]},
        "review": [dict(zip(("month", "state", "prev", "cur", "change", "growth"), r)) for r in q("SELECT * FROM review_list")[1]],
        "checks": checks,
        "sources": [dict(zip(("month", "url", "read_on"), r)) for r in read(ROOT / "data/sources.csv")[1:]],
    }
    page = (ROOT / "docs/template.html").read_text(encoding="utf-8")
    (ROOT / "docs/index.html").write_text(page.replace("/*DATA*/null", json.dumps(data, ensure_ascii=False)), encoding="utf-8")
    print(f"{len(fact_state)} state rows, {len(fact_nat)} national rows, {len(checks)} checks passed, "
          f"{len(data['review'])} rows on the review list")


if __name__ == "__main__":
    main()
