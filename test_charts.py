"""Unit checks for charts_funcs: the SVG each chart writes."""
import os
import tempfile

import charts_funcs as c

work = tempfile.mkdtemp(prefix="charts-test")
failures = 0


def check(name, ok, detail=""):
    global failures
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "  " + str(detail)[:200]))
    failures += 0 if ok else 1


p = c.bar(["أ", "ب"], [10, 20], عنوان="تجربة", ملف=os.path.join(work, "bar.svg"))
svg = open(p, encoding="utf-8").read()
check("bar returns the file path", p.endswith("bar.svg"))
check("bar svg has two bars", svg.count("<rect") == 3, svg.count("<rect"))  # background + 2
check("bar svg carries the title", "تجربة" in svg)
check("bar escapes markup", "&lt;" in c._esc("<"))

p = c.line(["س", "ص", "ع"], [1, 5, 3], ملف=os.path.join(work, "line.svg"))
svg = open(p, encoding="utf-8").read()
check("line svg has a polyline and three points",
      "<polyline" in svg and svg.count("<circle") == 3)

p = c.pie(["أ", "ب"], [75, 25], ملف=os.path.join(work, "pie.svg"))
svg = open(p, encoding="utf-8").read()
check("pie svg has two slices", svg.count("<path") == 2)
check("pie shows percentages", "75%" in svg and "25%" in svg)

try:
    c.bar(["أ"], [1, 2], ملف=os.path.join(work, "x.svg"))
    check("mismatched lengths are refused", False)
except ValueError:
    check("mismatched lengths are refused", True)

try:
    c.pie(["أ"], [-1], ملف=os.path.join(work, "y.svg"))
    check("pie refuses negative values", False)
except ValueError:
    check("pie refuses negative values", True)

one = c.pie(["أ"], [5], ملف=os.path.join(work, "one.svg"))
check("a single-value pie is a full circle", "<circle" in open(one, encoding="utf-8").read())

print()
print("failures:", failures)
raise SystemExit(1 if failures else 0)
