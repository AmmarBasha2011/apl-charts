"""
APL - charts: رسوم بيانية بسيطة بأسماء عربية، ناتج SVG.

    رسم_أعمدة(["يناير", "فبراير"], [10, 20], عنوان="المبيعات", ملف="مبيعات.svg")
    رسم_خطوط(["س", "ص"], [3, 7], ملف="تغير.svg")
    رسم_دائري(["أ", "ب"], [60, 40], ملف="نسب.svg")

كل دالة بترجع مسار ملف الـ SVG اللي اتكتب. مفيش حزم خارجية: الرسم SVG صافي.
"""

CHARTS_FUNCS = {
    "رسم_أعمدة": "_apl_charts.bar",
    "رسم_خطوط": "_apl_charts.line",
    "رسم_دائري": "_apl_charts.pie",
}

CHARTS_PATTERN = r"(?<![\w.\u0600-\u06FF])(" + "|".join(sorted(CHARTS_FUNCS.keys(), key=len, reverse=True)) + r")\s*\("

CHARTS_HELP = [
    "رسم_أعمدة(تسميات, قيم, عنوان='', ملف='chart.svg')  - رسم أعمدة",
    "رسم_خطوط(تسميات, قيم, عنوان='', ملف='chart.svg')   - رسم خطي",
    "رسم_دائري(تسميات, قيم, عنوان='', ملف='chart.svg')  - رسم دائري (نسب)",
]

IMPORT_NAME = "charts"
IMPORT_CHECK = r"_apl_charts\."
IMPORT_STATEMENT = ("from core.libraries import registry as _apl_reg; "
                    "_apl_charts = _apl_reg.module(next(e for e in _apl_reg.entries() if e['module'] == 'charts_funcs'))")

_COLORS = ["#4e79a7", "#f28e2b", "#e15759", "#76b7b2", "#59a14f",
           "#edc948", "#b07aa1", "#ff9da7", "#9c755f", "#bab0ac"]


def _esc(text):
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _check(labels, values):
    labels = [str(x) for x in labels]
    values = [float(x) for x in values]
    if not values:
        raise ValueError("القيم فاضية: مفيش حاجة تترسم")
    if len(labels) != len(values):
        raise ValueError("عدد التسميات لازم يساوي عدد القيم")
    return labels, values


def _write(path, width, height, body, title):
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" direction="rtl">',
        f'<rect width="{width}" height="{height}" fill="white"/>',
    ]
    if title:
        parts.append(f'<text x="{width / 2}" y="24" text-anchor="middle" '
                     f'font-family="sans-serif" font-size="16">{_esc(title)}</text>')
    parts.append(body)
    parts.append("</svg>")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    return str(path)


def bar(labels, values, عنوان="", ملف="chart.svg"):
    """رسم أعمدة: عمود لكل قيمة."""
    labels, values = _check(labels, values)
    width, height = 640, 400
    top, bottom, left = 50, 40, 50
    plot_h = height - top - bottom
    plot_w = width - left - 20
    hi = max(max(values), 0.0)
    lo = min(min(values), 0.0)
    span = (hi - lo) or 1.0

    def y(v):
        return top + (hi - v) / span * plot_h

    n = len(values)
    slot = plot_w / n
    bar_w = slot * 0.7
    zero = y(0.0)
    parts = [f'<line x1="{left}" y1="{zero:.1f}" x2="{width - 20}" y2="{zero:.1f}" stroke="#333"/>']
    for i, (lab, val) in enumerate(zip(labels, values)):
        x = left + i * slot + (slot - bar_w) / 2
        yy = min(y(val), zero)
        hh = abs(y(val) - zero) or 1.0
        color = _COLORS[i % len(_COLORS)]
        parts.append(f'<rect x="{x:.1f}" y="{yy:.1f}" width="{bar_w:.1f}" height="{hh:.1f}" fill="{color}"/>')
        parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{yy - 4:.1f}" text-anchor="middle" '
                     f'font-family="sans-serif" font-size="11">{val:g}</text>')
        parts.append(f'<text x="{x + bar_w / 2:.1f}" y="{height - 22}" text-anchor="middle" '
                     f'font-family="sans-serif" font-size="11">{_esc(lab)}</text>')
    return _write(ملف, width, height, "\n".join(parts), عنوان)


def line(labels, values, عنوان="", ملف="chart.svg"):
    """رسم خطي: نقاط موصولة بخط."""
    labels, values = _check(labels, values)
    width, height = 640, 400
    top, bottom, left = 50, 40, 50
    plot_h = height - top - bottom
    plot_w = width - left - 20
    hi, lo = max(values), min(values)
    span = (hi - lo) or 1.0
    n = len(values)

    def xy(i, v):
        x = left + (i / max(n - 1, 1)) * plot_w
        y = top + (hi - v) / span * plot_h
        return x, y

    pts = [xy(i, v) for i, v in enumerate(values)]
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    parts = [f'<polyline points="{path}" fill="none" stroke="{_COLORS[0]}" stroke-width="2"/>']
    for (x, y), lab, val in zip(pts, labels, values):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{_COLORS[0]}"/>')
        parts.append(f'<text x="{x:.1f}" y="{y - 8:.1f}" text-anchor="middle" '
                     f'font-family="sans-serif" font-size="11">{val:g}</text>')
        parts.append(f'<text x="{x:.1f}" y="{height - 22}" text-anchor="middle" '
                     f'font-family="sans-serif" font-size="11">{_esc(lab)}</text>')
    return _write(ملف, width, height, "\n".join(parts), عنوان)


def pie(labels, values, عنوان="", ملف="chart.svg"):
    """رسم دائري: قطاع لكل قيمة على قد نسبتها من المجموع."""
    import math
    labels, values = _check(labels, values)
    if any(v < 0 for v in values):
        raise ValueError("الرسم الدائري مش بيقبل قيم سالبة")
    total = sum(values)
    if total <= 0:
        raise ValueError("مجموع القيم لازم يكون أكبر من صفر")
    width, height = 640, 400
    cx, cy, r = 220, 210, 130
    parts = []
    angle = -math.pi / 2  # يبدأ من فوق
    legend_y = 80
    for i, (lab, val) in enumerate(zip(labels, values)):
        frac = val / total
        sweep = frac * 2 * math.pi
        x1, y1 = cx + r * math.cos(angle), cy + r * math.sin(angle)
        x2, y2 = cx + r * math.cos(angle + sweep), cy + r * math.sin(angle + sweep)
        large = 1 if sweep > math.pi else 0
        color = _COLORS[i % len(_COLORS)]
        if frac >= 1.0 - 1e-12:
            parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{color}"/>')
        else:
            parts.append(f'<path d="M {cx} {cy} L {x1:.1f} {y1:.1f} '
                         f'A {r} {r} 0 {large} 1 {x2:.1f} {y2:.1f} Z" fill="{color}"/>')
        # النسبة جوه القطاع: أرقام بس، من غير خلط عربي بإنجليزي في سطر واحد
        mid = angle + sweep / 2
        lx, ly = cx + 0.65 * r * math.cos(mid), cy + 0.65 * r * math.sin(mid)
        parts.append(f'<text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" '
                     f'font-family="sans-serif" font-size="12" fill="white">{frac * 100:.0f}%</text>')
        # المفتاح: مربع اللون وبعده الاسم العربي (نص عربي صافي بيرندر صح)
        parts.append(f'<rect x="430" y="{legend_y}" width="14" height="14" fill="{color}"/>')
        parts.append(f'<text x="452" y="{legend_y + 12}" font-family="sans-serif" '
                     f'font-size="13">{_esc(lab)}</text>')
        legend_y += 24
        angle += sweep
    return _write(ملف, width, height, "\n".join(parts), عنوان)
