# -*- coding: utf-8 -*-
"""练习纸与演示页的 HTML/SVG 渲染（字符串拼接 + html.escape）。"""

import html
import math
from typing import List, Sequence, Tuple

from polygon.core import (
    Question,
    diagonal_count,
    exterior_angle,
    interior_angle,
    interior_sum,
    name_polygon,
    sides_from_interior,
)

_SHEET_CSS = """
body { font-family: "Songti SC", "SimSun", "Noto Serif CJK SC", serif; margin: 0; padding: 0; background: #f5f5f5; color: #222; }
.page { width: 210mm; min-height: 297mm; margin: 8mm auto; padding: 12mm 14mm; background: #fff; box-sizing: border-box; }
h1 { text-align: center; font-size: 20pt; margin: 0 0 6pt; }
h2 { text-align: center; font-size: 16pt; }
.meta { text-align: right; font-size: 10pt; margin: 0 0 10pt; }
.question { font-size: 12pt; margin: 0 0 4pt; }
.blank { border-bottom: 1px dotted #999; height: 26pt; margin: 0 0 14pt; }
.answer-item { font-size: 12pt; margin: 0 0 6pt; }
@media print { body { background: #fff; } .page { margin: 0; box-shadow: none; } }
"""

_DEMO_CSS = """
body { font-family: "Songti SC", "SimSun", "Noto Serif CJK SC", serif; margin: 0; padding: 0; background: #fdf6e3; color: #333; }
.wrap { max-width: 860px; margin: 0 auto; padding: 24px; }
h1 { text-align: center; }
h2 { border-left: 6px solid #c00; padding-left: 10px; }
.demo { text-align: center; margin: 16px 0; }
.caption { text-align: center; font-size: 12pt; color: #666; margin-top: 6px; }
.cards { display: flex; flex-wrap: wrap; gap: 12px; margin: 12px 0; }
.card { background: #fff; border: 1px solid #ddd; border-radius: 8px; padding: 12px 16px; width: 46%; box-sizing: border-box; }
.card h3 { margin: 0 0 6px; color: #a00; }
.formula { font-size: 14pt; margin: 0 0 6px; }
.example { font-size: 11pt; color: #555; margin: 0; }
ul.examples li { margin: 0 0 8px; }
"""


def _escape(value: object) -> str:
    """对文本做 HTML 转义。"""
    return html.escape(str(value))


def _format_answer(q: Question) -> str:
    """按题目类型格式化答案文本。"""
    if q.kind == "angle":
        return "%.1f°" % q.answer
    return "%d" % int(round(q.answer))


def render_sheet(questions: Sequence[Question], answers: bool) -> str:
    """渲染 A4 练习纸，answers 为 True 时附加答案页。"""
    question_parts = []
    for idx, q in enumerate(questions, start=1):
        question_parts.append('<div class="question"><span>%d. %s</span></div>' % (idx, _escape(q.text)))
        question_parts.append('<div class="blank"></div>')
    questions_html = "\n".join(question_parts)

    answer_html = ""
    if answers:
        answer_parts = []
        for idx, q in enumerate(questions, start=1):
            answer_parts.append('<li class="answer-item">%d. %s</li>' % (idx, _escape(_format_answer(q))))
        answer_html = '<div class="page"><h2>答案页</h2><ol>%s</ol></div>' % "\n".join(answer_parts)

    return (
        "<!DOCTYPE html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>多边形内角和与外角练习</title>\n"
        "<style>%s</style>\n"
        "</head>\n"
        "<body>\n"
        '<div class="page">\n'
        "<h1>多边形内角和与外角练习</h1>\n"
        '<p class="meta">姓名：____________ 日期：____________</p>\n'
        "%s\n"
        "</div>\n"
        "%s\n"
        "</body>\n"
        "</html>\n"
    ) % (_SHEET_CSS, questions_html, answer_html)


def _polygon_points(sides: int, cx: float, cy: float, r: float) -> List[Tuple[float, float]]:
    """计算正多边形顶点坐标，第一个顶点在正上方。"""
    points = []
    for i in range(sides):
        theta = math.pi / 2.0 + 2.0 * math.pi * i / sides
        points.append((cx + r * math.cos(theta), cy - r * math.sin(theta)))
    return points


def _triangulation_svg(sides: int) -> str:
    """生成从顶点 1 引对角线剖分多边形的 SVG。"""
    points = _polygon_points(sides, 150.0, 130.0, 90.0)
    parts = []
    parts.append('<svg width="300" height="260" viewBox="0 0 300 260" xmlns="http://www.w3.org/2000/svg">')
    colors = ("#fff7e6", "#e6f7ff", "#f6ffed", "#fff0f6")
    for t in range(1, sides - 1):
        tri = " ".join("%.1f,%.1f" % points[i] for i in (0, t, t + 1))
        parts.append('<polygon points="%s" fill="%s" stroke="none"/>' % (tri, colors[t % len(colors)]))
    outline = " ".join("%.1f,%.1f" % (x, y) for x, y in points)
    parts.append('<polygon points="%s" fill="none" stroke="#333" stroke-width="2"/>' % outline)
    for t in range(2, sides - 1):
        x0, y0 = points[0]
        xt, yt = points[t]
        parts.append(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c00" stroke-width="1.5" stroke-dasharray="4,3"/>'
            % (x0, y0, xt, yt)
        )
    for i, (x, y) in enumerate(points, start=1):
        parts.append('<circle cx="%.1f" cy="%.1f" r="4" fill="#333"/>' % (x, y))
        parts.append('<text x="%.1f" y="%.1f" font-size="13" text-anchor="middle">%d</text>' % (x, y - 14, i))
    parts.append("</svg>")
    return "\n".join(parts)


def render_demo() -> str:
    """渲染演示页：内角剖分 SVG、公式卡片与示例。"""
    n = 6
    svg = _triangulation_svg(n)
    caption = "%s从顶点 1 引对角线，被分成 %d（= %d-2）个三角形" % (name_polygon(n), n - 2, n)

    cards = [
        ("内角和", "(n-2)×180°", "五边形内角和 = (5-2)×180° = %d°" % interior_sum(5)),
        ("正 n 边形每个内角", "(n-2)×180°÷n", "正六边形每个内角 = (6-2)×180°÷6 = %.1f°" % interior_angle(6)),
        ("外角和", "恒为 360°", "正六边形每个外角 = 360°÷6 = %.1f°" % exterior_angle(6)),
        ("对角线数", "n(n-3)÷2", "八边形对角线数 = 8×(8-3)÷2 = %d" % diagonal_count(8)),
    ]
    card_parts = []
    for title, formula, example in cards:
        card_parts.append(
            '<div class="card"><h3>%s</h3><p class="formula">%s</p><p class="example">%s</p></div>'
            % (_escape(title), _escape(formula), _escape(example))
        )

    reverse_n = sides_from_interior(108.0)
    examples = [
        "从多边形的一个顶点引对角线，可以把 n 边形分成 n-2 个三角形，例如 %s 被分成 %d 个三角形。" % (name_polygon(n), n - 2),
        "由每个内角 108° 反推：n = 360°÷(180°-108°) = %d，即%s。" % (reverse_n, name_polygon(reverse_n)),
        "外角和恒为 360°：任意多边形的外角和都与边数无关。",
    ]
    example_parts = ["<li>%s</li>" % _escape(item) for item in examples]

    return (
        "<!DOCTYPE html>\n"
        '<html lang="zh-CN">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        "<title>多边形内角和与外角演示</title>\n"
        "<style>%s</style>\n"
        "</head>\n"
        "<body>\n"
        '<div class="wrap">\n'
        "<h1>多边形内角和与外角</h1>\n"
        "<h2>内角剖分示意</h2>\n"
        '<div class="demo">%s</div>\n'
        '<p class="caption">%s</p>\n'
        "<h2>公式卡片</h2>\n"
        '<div class="cards">%s</div>\n'
        "<h2>示例</h2>\n"
        '<ul class="examples">%s</ul>\n'
        "</div>\n"
        "</body>\n"
        "</html>\n"
    ) % (_DEMO_CSS, svg, _escape(caption), "\n".join(card_parts), "\n".join(example_parts))
