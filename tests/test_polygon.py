# -*- coding: utf-8 -*-
"""polygon 单元测试：公式、边界校验、题目生成、HTML 渲染与命令行。"""

import contextlib
import html.parser
import io
import os
import tempfile
import unittest

from polygon import cli, core, render


class _StringIOWithReconfigure(io.StringIO):
    """带 reconfigure 方法的 StringIO，模拟真实控制台流。"""

    def reconfigure(self, encoding=None, errors=None, newline=None):
        pass


def _run_cli(argv):
    """运行 cli.main 并返回 (退出码, stdout, stderr)。"""
    out = _StringIOWithReconfigure()
    err = _StringIOWithReconfigure()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(list(argv))
    return code, out.getvalue(), err.getvalue()


def _run_cli_system_exit(argv, testcase):
    """运行 cli.main，断言抛出 SystemExit 并返回 (退出码, stdout, stderr)。"""
    out = _StringIOWithReconfigure()
    err = _StringIOWithReconfigure()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        with testcase.assertRaises(SystemExit) as cm:
            cli.main(list(argv))
    return cm.exception.code, out.getvalue(), err.getvalue()


def _assert_parses(testcase, text):
    """断言 HTML/SVG 文本能被 html.parser 正常解析。"""
    parser = html.parser.HTMLParser()
    parser.feed(text)
    parser.close()


class CoreFormulaTests(unittest.TestCase):
    """内角和、每个内角、每个外角、对角线数公式测试。"""

    def test_interior_sum_triangle(self):
        self.assertEqual(core.interior_sum(3), 180)

    def test_interior_sum_quadrilateral(self):
        self.assertEqual(core.interior_sum(4), 360)

    def test_interior_sum_pentagon(self):
        self.assertEqual(core.interior_sum(5), 540)

    def test_interior_sum_hexagon(self):
        self.assertEqual(core.interior_sum(6), 720)

    def test_interior_sum_max_sides(self):
        self.assertEqual(core.interior_sum(100), 17640)

    def test_interior_sum_formula_whole_range(self):
        for n in range(3, 101):
            self.assertEqual(core.interior_sum(n), (n - 2) * 180)

    def test_interior_sum_zero_raises(self):
        with self.assertRaises(ValueError):
            core.interior_sum(0)

    def test_interior_sum_negative_raises(self):
        with self.assertRaises(ValueError):
            core.interior_sum(-5)

    def test_interior_sum_below_min_raises(self):
        with self.assertRaises(ValueError):
            core.interior_sum(2)

    def test_interior_sum_above_max_raises(self):
        with self.assertRaises(ValueError):
            core.interior_sum(101)

    def test_interior_sum_bool_raises(self):
        with self.assertRaises(ValueError):
            core.interior_sum(True)

    def test_interior_sum_float_raises(self):
        with self.assertRaises(ValueError):
            core.interior_sum(5.0)

    def test_interior_sum_str_raises(self):
        with self.assertRaises(ValueError):
            core.interior_sum("5")

    def test_interior_angle_pentagon(self):
        self.assertEqual(core.interior_angle(5), 108.0)

    def test_interior_angle_hexagon(self):
        self.assertEqual(core.interior_angle(6), 120.0)

    def test_interior_angle_triangle(self):
        self.assertEqual(core.interior_angle(3), 60.0)

    def test_interior_angle_quadrilateral(self):
        self.assertEqual(core.interior_angle(4), 90.0)

    def test_interior_angle_max_sides(self):
        self.assertEqual(core.interior_angle(100), 176.4)

    def test_interior_angle_bool_raises(self):
        with self.assertRaises(ValueError):
            core.interior_angle(True)

    def test_interior_angle_below_min_raises(self):
        with self.assertRaises(ValueError):
            core.interior_angle(2)

    def test_exterior_angle_pentagon(self):
        self.assertEqual(core.exterior_angle(5), 72.0)

    def test_exterior_angle_hexagon(self):
        self.assertEqual(core.exterior_angle(6), 60.0)

    def test_exterior_angle_triangle(self):
        self.assertEqual(core.exterior_angle(3), 120.0)

    def test_exterior_angle_decagon(self):
        self.assertEqual(core.exterior_angle(10), 36.0)

    def test_exterior_angle_bool_raises(self):
        with self.assertRaises(ValueError):
            core.exterior_angle(True)

    def test_exterior_angle_above_max_raises(self):
        with self.assertRaises(ValueError):
            core.exterior_angle(101)

    def test_exterior_sum_always_360(self):
        for n in range(3, 101):
            self.assertAlmostEqual(n * core.exterior_angle(n), 360.0, places=6)

    def test_diagonal_pentagon(self):
        self.assertEqual(core.diagonal_count(5), 5)

    def test_diagonal_octagon(self):
        self.assertEqual(core.diagonal_count(8), 20)

    def test_diagonal_triangle(self):
        self.assertEqual(core.diagonal_count(3), 0)

    def test_diagonal_quadrilateral(self):
        self.assertEqual(core.diagonal_count(4), 2)

    def test_diagonal_max_sides(self):
        self.assertEqual(core.diagonal_count(100), 4850)

    def test_diagonal_bool_raises(self):
        with self.assertRaises(ValueError):
            core.diagonal_count(True)

    def test_diagonal_below_min_raises(self):
        with self.assertRaises(ValueError):
            core.diagonal_count(2)

    def test_diagonal_above_max_raises(self):
        with self.assertRaises(ValueError):
            core.diagonal_count(101)


class SidesFromTests(unittest.TestCase):
    """由内角/外角反推边数测试。"""

    def test_sides_from_interior_108(self):
        self.assertEqual(core.sides_from_interior(108.0), 5)

    def test_sides_from_interior_120(self):
        self.assertEqual(core.sides_from_interior(120.0), 6)

    def test_sides_from_interior_60(self):
        self.assertEqual(core.sides_from_interior(60.0), 3)

    def test_sides_from_interior_90(self):
        self.assertEqual(core.sides_from_interior(90.0), 4)

    def test_sides_from_interior_176_4(self):
        self.assertEqual(core.sides_from_interior(176.4), 100)

    def test_sides_from_interior_nan_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_interior(float("nan"))

    def test_sides_from_interior_inf_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_interior(float("inf"))

    def test_sides_from_interior_neg_inf_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_interior(float("-inf"))

    def test_sides_from_interior_zero_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_interior(0.0)

    def test_sides_from_interior_negative_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_interior(-10.0)

    def test_sides_from_interior_180_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_interior(180.0)

    def test_sides_from_interior_bool_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_interior(True)

    def test_sides_from_interior_no_integer_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_interior(105.0)

    def test_sides_from_exterior_72(self):
        self.assertEqual(core.sides_from_exterior(72.0), 5)

    def test_sides_from_exterior_60(self):
        self.assertEqual(core.sides_from_exterior(60.0), 6)

    def test_sides_from_exterior_120_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_exterior(120.0)

    def test_sides_from_exterior_36(self):
        self.assertEqual(core.sides_from_exterior(36.0), 10)

    def test_sides_from_exterior_3_6(self):
        self.assertEqual(core.sides_from_exterior(3.6), 100)

    def test_sides_from_exterior_nan_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_exterior(float("nan"))

    def test_sides_from_exterior_inf_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_exterior(float("inf"))

    def test_sides_from_exterior_zero_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_exterior(0.0)

    def test_sides_from_exterior_negative_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_exterior(-20.0)

    def test_sides_from_exterior_bool_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_exterior(True)

    def test_sides_from_exterior_no_integer_raises(self):
        with self.assertRaises(ValueError):
            core.sides_from_exterior(65.0)


class CheckMatchTests(unittest.TestCase):
    """check_match 容差校验测试。"""

    def test_check_match_pentagon_true(self):
        matched, _ = core.check_match(5, 108.0)
        self.assertTrue(matched)

    def test_check_match_hexagon_true(self):
        matched, _ = core.check_match(6, 120.0)
        self.assertTrue(matched)

    def test_check_match_triangle_true(self):
        matched, _ = core.check_match(3, 60.0)
        self.assertTrue(matched)

    def test_check_match_wrong_angle_false(self):
        matched, reason = core.check_match(5, 100.0)
        self.assertFalse(matched)
        self.assertTrue(reason.startswith("不匹配"))

    def test_check_match_other_sides_false(self):
        matched, _ = core.check_match(6, 108.0)
        self.assertFalse(matched)

    def test_check_match_reason_prefix_true(self):
        matched, reason = core.check_match(5, 108.0)
        self.assertTrue(matched)
        self.assertTrue(reason.startswith("匹配"))

    def test_check_match_reason_not_empty(self):
        _, reason = core.check_match(5, 100.0)
        self.assertTrue(len(reason) > 0)

    def test_check_match_tolerance_inside(self):
        matched, _ = core.check_match(5, 108.0000001)
        self.assertTrue(matched)

    def test_check_match_tolerance_outside(self):
        matched, _ = core.check_match(5, 108.001)
        self.assertFalse(matched)

    def test_check_match_bool_sides_raises(self):
        with self.assertRaises(ValueError):
            core.check_match(True, 108.0)

    def test_check_match_nan_raises(self):
        with self.assertRaises(ValueError):
            core.check_match(5, float("nan"))

    def test_check_match_inf_raises(self):
        with self.assertRaises(ValueError):
            core.check_match(5, float("inf"))

    def test_check_match_zero_raises(self):
        with self.assertRaises(ValueError):
            core.check_match(5, 0.0)

    def test_check_match_180_raises(self):
        with self.assertRaises(ValueError):
            core.check_match(5, 180.0)

    def test_check_match_below_min_sides_raises(self):
        with self.assertRaises(ValueError):
            core.check_match(2, 108.0)


class NamePolygonTests(unittest.TestCase):
    """中文多边形名称测试。"""

    def test_name_triangle(self):
        self.assertEqual(core.name_polygon(3), "三角形")

    def test_name_quadrilateral(self):
        self.assertEqual(core.name_polygon(4), "四边形")

    def test_name_pentagon(self):
        self.assertEqual(core.name_polygon(5), "五边形")

    def test_name_hexagon(self):
        self.assertEqual(core.name_polygon(6), "六边形")

    def test_name_octagon(self):
        self.assertEqual(core.name_polygon(8), "八边形")

    def test_name_twelve(self):
        self.assertEqual(core.name_polygon(12), "十二边形")

    def test_name_generic(self):
        self.assertEqual(core.name_polygon(17), "17 边形")

    def test_name_invalid_raises(self):
        with self.assertRaises(ValueError):
            core.name_polygon(2)


class QuestionTests(unittest.TestCase):
    """题目生成与随机种子测试。"""

    def test_make_questions_count_8(self):
        self.assertEqual(len(core.make_questions(8, 1)), 8)

    def test_make_questions_count_1(self):
        self.assertEqual(len(core.make_questions(1, 1)), 1)

    def test_make_questions_count_50(self):
        self.assertEqual(len(core.make_questions(50, 1)), 50)

    def test_make_questions_count_0_raises(self):
        with self.assertRaises(ValueError):
            core.make_questions(0, 1)

    def test_make_questions_count_51_raises(self):
        with self.assertRaises(ValueError):
            core.make_questions(51, 1)

    def test_make_questions_count_bool_raises(self):
        with self.assertRaises(ValueError):
            core.make_questions(True, 1)

    def test_make_questions_seed_reproducible(self):
        a = core.make_questions(8, 1)
        b = core.make_questions(8, 1)
        self.assertEqual([q.text for q in a], [q.text for q in b])
        self.assertEqual([q.answer for q in a], [q.answer for q in b])

    def test_make_questions_different_seed_differs(self):
        a = core.make_questions(8, 1)
        b = core.make_questions(8, 2)
        self.assertNotEqual([q.text for q in a], [q.text for q in b])

    def test_make_questions_seed_negative_raises(self):
        with self.assertRaises(ValueError):
            core.make_questions(8, -1)

    def test_make_questions_seed_too_large_raises(self):
        with self.assertRaises(ValueError):
            core.make_questions(8, 2 ** 31)

    def test_make_questions_seed_max_ok(self):
        self.assertEqual(len(core.make_questions(4, 2 ** 31 - 1)), 4)

    def test_make_questions_seed_bool_raises(self):
        with self.assertRaises(ValueError):
            core.make_questions(8, True)

    def test_make_questions_all_kinds_covered(self):
        qs = core.make_questions(8, 1)
        kinds = set(q.kind for q in qs)
        self.assertEqual(kinds, set(("sum", "angle", "sides", "diagonal")))

    def test_make_questions_sides_in_range(self):
        for q in core.make_questions(50, 3):
            self.assertGreaterEqual(q.sides, 3)
            self.assertLessEqual(q.sides, 100)

    def test_make_questions_text_not_empty(self):
        for q in core.make_questions(8, 1):
            self.assertTrue(len(q.text) > 0)

    def test_make_questions_answers_correct(self):
        for q in core.make_questions(8, 7):
            if q.kind == "sum":
                self.assertEqual(q.answer, float(core.interior_sum(q.sides)))
            elif q.kind == "angle":
                self.assertAlmostEqual(q.answer, core.interior_angle(q.sides), places=6)
            elif q.kind == "sides":
                self.assertEqual(q.answer, float(q.sides))
            else:
                self.assertEqual(q.answer, float(core.diagonal_count(q.sides)))


class RenderSheetTests(unittest.TestCase):
    """练习纸 HTML 渲染测试。"""

    def _questions(self):
        return core.make_questions(8, 1)

    def test_render_sheet_parseable(self):
        _assert_parses(self, render.render_sheet(self._questions(), False))

    def test_render_sheet_contains_title(self):
        html_text = render.render_sheet(self._questions(), False)
        self.assertIn("多边形内角和与外角练习", html_text)

    def test_render_sheet_contains_question_numbers(self):
        html_text = render.render_sheet(self._questions(), False)
        self.assertIn("8.", html_text)

    def test_render_sheet_contains_all_texts(self):
        html_text = render.render_sheet(self._questions(), False)
        for q in self._questions():
            self.assertIn(q.text, html_text)

    def test_render_sheet_no_answers_by_default(self):
        html_text = render.render_sheet(self._questions(), False)
        self.assertNotIn("答案页", html_text)

    def test_render_sheet_answers_page_when_true(self):
        html_text = render.render_sheet(self._questions(), True)
        self.assertIn("答案页", html_text)

    def test_render_sheet_answers_include_values(self):
        html_text = render.render_sheet(self._questions(), True)
        self.assertEqual(html_text.count('class="answer-item"'), len(self._questions()))

    def test_render_sheet_escapes_html_in_text(self):
        q = core.Question("sum", 3, 180.0, "<b>测试</b>")
        html_text = render.render_sheet([q], False)
        self.assertIn("&lt;b&gt;", html_text)
        self.assertNotIn("<b>测试</b>", html_text)

    def test_render_sheet_empty_questions_parseable(self):
        _assert_parses(self, render.render_sheet([], False))

    def test_render_sheet_empty_questions_no_numbers(self):
        html_text = render.render_sheet([], False)
        self.assertNotIn("1.", html_text)


class RenderDemoTests(unittest.TestCase):
    """演示页 HTML/SVG 渲染测试。"""

    def test_render_demo_parseable(self):
        _assert_parses(self, render.render_demo())

    def test_render_demo_contains_svg(self):
        self.assertIn("<svg", render.render_demo())

    def test_render_demo_contains_triangulation_text(self):
        self.assertIn("三角形", render.render_demo())

    def test_render_demo_contains_formula_cards(self):
        html_text = render.render_demo()
        for keyword in ("内角和", "外角和", "对角线数", "每个内角"):
            self.assertIn(keyword, html_text)

    def test_render_demo_contains_example_values(self):
        html_text = render.render_demo()
        for value in ("540°", "120.0°", "60.0°", "20"):
            self.assertIn(value, html_text)

    def test_render_demo_contains_doctype(self):
        self.assertIn("<!DOCTYPE html>", render.render_demo())

    def test_render_demo_svg_has_polygon(self):
        self.assertIn("<polygon", render.render_demo())


class WriteTextTests(unittest.TestCase):
    """写文件辅助函数测试。"""

    def test_write_text_success(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "a.html")
            core.write_text(path, "内容")
            with open(path, "r", encoding="utf-8") as f:
                self.assertEqual(f.read(), "内容")

    def test_write_text_utf8_chinese(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "b.html")
            core.write_text(path, "内角和 540°（中文）")
            with open(path, "r", encoding="utf-8") as f:
                self.assertIn("540°", f.read())

    def test_write_text_directory_raises(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ValueError):
                core.write_text(td, "内容")

    def test_write_text_empty_path_raises(self):
        with self.assertRaises(ValueError):
            core.write_text("", "内容")


class CliTests(unittest.TestCase):
    """命令行子命令测试。"""

    def test_main_sum_success(self):
        code, out, err = _run_cli(["sum", "--sides", "5"])
        self.assertEqual(code, 0)
        self.assertIn("540°", out)
        self.assertIn("360°", out)
        self.assertIn("5", out)

    def test_main_sum_large_sides(self):
        code, out, _ = _run_cli(["sum", "--sides", "100"])
        self.assertEqual(code, 0)
        self.assertIn("17640°", out)

    def test_main_interior_success(self):
        code, out, _ = _run_cli(["interior", "--sides", "6"])
        self.assertEqual(code, 0)
        self.assertIn("120.0°", out)
        self.assertIn("60.0°", out)

    def test_main_sides_interior_success(self):
        code, out, _ = _run_cli(["sides", "--interior", "108"])
        self.assertEqual(code, 0)
        self.assertIn("5", out)

    def test_main_sides_exterior_success(self):
        code, out, _ = _run_cli(["sides", "--exterior", "72"])
        self.assertEqual(code, 0)
        self.assertIn("5", out)

    def test_main_check_match_success(self):
        code, out, _ = _run_cli(["check", "--sides", "5", "--interior", "108"])
        self.assertEqual(code, 0)
        self.assertIn("匹配", out)

    def test_main_check_not_match_success(self):
        code, out, _ = _run_cli(["check", "--sides", "5", "--interior", "100"])
        self.assertEqual(code, 0)
        self.assertIn("不匹配", out)

    def test_main_diagonal_success(self):
        code, out, _ = _run_cli(["diagonal", "--sides", "8"])
        self.assertEqual(code, 0)
        self.assertIn("20", out)

    def test_main_sheet_success(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "sheet.html")
            code, out, _ = _run_cli(["sheet", "--count", "8", "--seed", "1", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))
            self.assertIn("已生成练习纸", out)
            with open(path, "r", encoding="utf-8") as f:
                _assert_parses(self, f.read())

    def test_main_sheet_answers_success(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "sheet.html")
            code, _, _ = _run_cli(["sheet", "--count", "4", "--seed", "1", "-o", path, "--answers"])
            self.assertEqual(code, 0)
            with open(path, "r", encoding="utf-8") as f:
                self.assertIn("答案页", f.read())

    def test_main_demo_success(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "demo.html")
            code, out, _ = _run_cli(["demo", "-o", path])
            self.assertEqual(code, 0)
            self.assertTrue(os.path.exists(path))
            self.assertIn("已生成演示页", out)
            with open(path, "r", encoding="utf-8") as f:
                _assert_parses(self, f.read())

    def test_main_sum_bad_sides_returns_2(self):
        code, _, err = _run_cli(["sum", "--sides", "2"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_sum_nan_sides_system_exit(self):
        code, _, _ = _run_cli_system_exit(["sum", "--sides", "nan"], self)
        self.assertEqual(code, 2)

    def test_main_interior_bad_sides_returns_2(self):
        code, _, err = _run_cli(["interior", "--sides", "101"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_sides_no_match_returns_2(self):
        code, _, err = _run_cli(["sides", "--interior", "105"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_sides_both_given_system_exit(self):
        code, _, _ = _run_cli_system_exit(
            ["sides", "--interior", "108", "--exterior", "72"], self
        )
        self.assertEqual(code, 2)

    def test_main_sides_neither_given_system_exit(self):
        code, _, _ = _run_cli_system_exit(["sides"], self)
        self.assertEqual(code, 2)

    def test_main_check_bad_angle_returns_2(self):
        code, _, err = _run_cli(["check", "--sides", "5", "--interior", "200"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_check_nan_angle_returns_2(self):
        code, _, err = _run_cli(["check", "--sides", "5", "--interior", "nan"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_check_inf_angle_returns_2(self):
        code, _, err = _run_cli(["check", "--sides", "5", "--interior", "inf"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_diagonal_bad_sides_returns_2(self):
        code, _, err = _run_cli(["diagonal", "--sides", "0"])
        self.assertEqual(code, 2)
        self.assertIn("错误：", err)

    def test_main_sheet_bad_count_returns_2(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "sheet.html")
            code, _, err = _run_cli(["sheet", "--count", "0", "-o", path])
            self.assertEqual(code, 2)
            self.assertIn("错误：", err)

    def test_main_sheet_bad_seed_returns_2(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "sheet.html")
            code, _, err = _run_cli(["sheet", "--seed", "-1", "-o", path])
            self.assertEqual(code, 2)
            self.assertIn("错误：", err)

    def test_main_sheet_missing_output_system_exit(self):
        code, _, _ = _run_cli_system_exit(["sheet"], self)
        self.assertEqual(code, 2)

    def test_main_demo_bad_output_returns_2(self):
        with tempfile.TemporaryDirectory() as td:
            code, _, err = _run_cli(["demo", "-o", td])
            self.assertEqual(code, 2)
            self.assertIn("错误：", err)

    def test_main_no_command_system_exit(self):
        code, _, _ = _run_cli_system_exit([], self)
        self.assertEqual(code, 2)

    def test_main_unknown_command_system_exit(self):
        code, _, _ = _run_cli_system_exit(["frobnicate"], self)
        self.assertEqual(code, 2)

    def test_main_help_system_exit_zero(self):
        code, out, _ = _run_cli_system_exit(["--help"], self)
        self.assertEqual(code, 0)
        self.assertIn("polygon", out)


if __name__ == "__main__":
    unittest.main()
