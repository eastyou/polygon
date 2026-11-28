# -*- coding: utf-8 -*-
"""polygon 命令行入口。"""

import argparse
import sys
from typing import Optional, Sequence

from polygon import core, render


def _ensure_utf8_console() -> None:
    """尽量让 stdout/stderr 使用 UTF-8 编码输出。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (ValueError, OSError):
            pass


def _build_parser() -> argparse.ArgumentParser:
    """构建带子命令的参数解析器。"""
    parser = argparse.ArgumentParser(
        prog="polygon", description="初中数学：多边形内角和与外角"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_sum = sub.add_parser("sum", help="求多边形内角和、外角和与对角线数")
    p_sum.add_argument("--sides", type=int, required=True, help="边数（3 到 100 的整数）")
    p_sum.set_defaults(func=_cmd_sum)

    p_interior = sub.add_parser("interior", help="求正多边形每个内角与外角")
    p_interior.add_argument("--sides", type=int, required=True, help="边数（3 到 100 的整数）")
    p_interior.set_defaults(func=_cmd_interior)

    p_sides = sub.add_parser("sides", help="由每个内角或外角反推边数")
    group = p_sides.add_mutually_exclusive_group(required=True)
    group.add_argument("--interior", type=float, help="每个内角（0 到 180 之间）")
    group.add_argument("--exterior", type=float, help="每个外角（0 到 120 之间）")
    p_sides.set_defaults(func=_cmd_sides)

    p_check = sub.add_parser("check", help="校验边数与单个内角是否匹配")
    p_check.add_argument("--sides", type=int, required=True, help="边数（3 到 100 的整数）")
    p_check.add_argument("--interior", type=float, required=True, help="单个内角（0 到 180 之间）")
    p_check.set_defaults(func=_cmd_check)

    p_diagonal = sub.add_parser("diagonal", help="求多边形对角线数")
    p_diagonal.add_argument("--sides", type=int, required=True, help="边数（3 到 100 的整数）")
    p_diagonal.set_defaults(func=_cmd_diagonal)

    p_sheet = sub.add_parser("sheet", help="生成 A4 练习纸")
    p_sheet.add_argument("--count", type=int, default=8, help="题目数量（1 到 50，默认 8）")
    p_sheet.add_argument("--seed", type=int, default=1, help="随机种子（0 到 2**31-1，默认 1）")
    p_sheet.add_argument("-o", "--output", required=True, help="输出 HTML 文件路径")
    p_sheet.add_argument("--answers", action="store_true", help="附带答案页")
    p_sheet.set_defaults(func=_cmd_sheet)

    p_demo = sub.add_parser("demo", help="生成演示页")
    p_demo.add_argument("-o", "--output", required=True, help="输出 HTML 文件路径")
    p_demo.set_defaults(func=_cmd_demo)

    return parser


def _cmd_sum(args: argparse.Namespace) -> None:
    sides = args.sides
    print("多边形（%s，%d 边）：" % (core.name_polygon(sides), sides))
    print("内角和 = (%d-2)×180° = %d°" % (sides, core.interior_sum(sides)))
    print("外角和 = 360°（任意多边形外角和恒为 360°）")
    print("对角线数 = %d×(%d-3)/2 = %d" % (sides, sides, core.diagonal_count(sides)))


def _cmd_interior(args: argparse.Namespace) -> None:
    sides = args.sides
    print("正%s的每个内角 = (%d-2)×180°/%d = %.1f°" % (core.name_polygon(sides), sides, sides, core.interior_angle(sides)))
    print("每个外角 = 360°/%d = %.1f°（外角和恒为 360°）" % (sides, core.exterior_angle(sides)))


def _cmd_sides(args: argparse.Namespace) -> None:
    if args.interior is not None:
        n = core.sides_from_interior(args.interior)
        print("由每个内角 %.4f° 反推：n = 360°/(180°-%.4f°) = %d" % (args.interior, args.interior, n))
    else:
        n = core.sides_from_exterior(args.exterior)
        print("由每个外角 %.4f° 反推：n = 360°/%.4f° = %d" % (args.exterior, args.exterior, n))
    print("该正多边形有 %d 条边（%s）。" % (n, core.name_polygon(n)))


def _cmd_check(args: argparse.Namespace) -> None:
    matched, reason = core.check_match(args.sides, args.interior)
    print(reason)


def _cmd_diagonal(args: argparse.Namespace) -> None:
    sides = args.sides
    print("%s（%d 边）的对角线数 = %d×(%d-3)/2 = %d" % (core.name_polygon(sides), sides, sides, sides, core.diagonal_count(sides)))


def _cmd_sheet(args: argparse.Namespace) -> None:
    questions = core.make_questions(args.count, args.seed)
    content = render.render_sheet(questions, args.answers)
    core.write_text(args.output, content)
    note = "（含答案页）" if args.answers else ""
    print("已生成练习纸：%s，共 %d 题%s" % (args.output, len(questions), note))


def _cmd_demo(args: argparse.Namespace) -> None:
    content = render.render_demo()
    core.write_text(args.output, content)
    print("已生成演示页：%s" % args.output)


def _run(args: argparse.Namespace) -> int:
    handler = getattr(args, "func", None)
    if handler is None:
        raise ValueError("缺少子命令")
    handler(args)
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    """命令行入口，成功返回 0，输入非法或写文件失败返回 2。"""
    _ensure_utf8_console()
    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        return _run(args)
    except (TypeError, ValueError) as exc:
        print("错误：%s" % exc, file=sys.stderr)
        return 2
