"""Data-quality checks. Every figure is a whole rupee crore, so totals may differ by rounding only."""
from .states import STATES

STATE_TOTAL_TOLERANCE = 5     # 38 rounded rows against one rounded total
NATIONAL_TOLERANCE = 1        # two or three rounded parts against one rounded total


def growth_range(prev, cur):
    """Lowest and highest growth % possible given both inputs were rounded to a whole crore."""
    low = 100 * ((cur - 0.5) / (prev + 0.5) - 1)
    high = 100 * ((cur + 0.5) / max(prev - 0.5, 0.01) - 1)
    return low, high


def check_month(month, states, total, national):
    """states: {name: (prev, cur, published %)}, total: (prev, cur, %), national: {metric: (prev, cur)}"""
    out = []

    def add(name, ok, detail):
        out.append({"month": month, "check": name, "result": "PASS" if ok else "FAIL", "detail": detail})

    missing = sorted(set(STATES) ^ set(states))
    add("All 38 rows present", not missing, "38 rows" if not missing else "Differs: " + ", ".join(missing))
    for i, label in ((0, "last year"), (1, "this year")):
        diff = sum(v[i] for v in states.values()) - total[i]
        add(f"States add to published total, {label}", abs(diff) <= STATE_TOTAL_TOLERANCE,
            f"Difference {diff:+d} crore")
    bad = []
    for name, (p, c, pub) in states.items():
        low, high = growth_range(p, c)
        if not low - 0.5 <= pub <= high + 0.5:
            bad.append(name)
    add("Published growth rates recompute", not bad, "38 of 38 agree" if not bad else "Check " + ", ".join(bad))
    n = national
    for name, parts, whole in (
        ("CGST + SGST + IGST = gross domestic", (("CGST", 1), ("SGST", 1), ("IGST domestic", 1)), "Gross domestic"),
        ("Domestic + imports = total gross", (("Gross domestic", 1), ("Gross import", 1)), "Total gross"),
        ("Gross - refunds = net", (("Total gross", 1), ("Total refunds", -1)), "Total net"),
    ):
        d = [sum(s * n[m][i] for m, s in parts) - n[whole][i] for i in (0, 1)]
        add(name, max(map(abs, d)) <= NATIONAL_TOLERANCE, f"Differences {d[0]:+d} and {d[1]:+d} crore")
    same = tuple(n["Gross domestic"]) == tuple(total[:2])
    add("State table total = national domestic total", same, f"{total[0]:,} and {total[1]:,}")
    return out
