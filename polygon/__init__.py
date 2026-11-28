# -*- coding: utf-8 -*-
"""初中数学：多边形内角和与外角。

提供内角和、正多边形每个内角/外角、边数反推、对角线数等公式，
以及练习纸与演示页的 HTML 生成。
"""

from polygon.core import (
    Question,
    check_match,
    diagonal_count,
    exterior_angle,
    interior_angle,
    interior_sum,
    make_questions,
    name_polygon,
    sides_from_exterior,
    sides_from_interior,
    write_text,
)
from polygon.render import render_demo, render_sheet

__version__ = "0.1.0"

__all__ = [
    "Question",
    "__version__",
    "check_match",
    "diagonal_count",
    "exterior_angle",
    "interior_angle",
    "interior_sum",
    "make_questions",
    "name_polygon",
    "render_demo",
    "render_sheet",
    "sides_from_exterior",
    "sides_from_interior",
    "write_text",
]
