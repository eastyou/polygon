# -*- coding: utf-8 -*-
"""多边形内角和与外角的公式计算、输入校验与练习题目生成。

公式：n 边形内角和 = (n-2)×180°；正 n 边形每个内角 = (n-2)×180°/n；
外角和恒为 360°；正 n 边形每个外角 = 360°/n；对角线数 = n(n-3)/2。
"""

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

MIN_SIDES: int = 3
MAX_SIDES: int = 100
MIN_COUNT: int = 1
MAX_COUNT: int = 50
MAX_SEED: int = 2 ** 31 - 1
TOLERANCE: float = 1e-6

_NUM_NAMES: dict = {
    3: "三角形",
    4: "四边形",
    5: "五边形",
    6: "六边形",
    7: "七边形",
    8: "八边形",
    9: "九边形",
    10: "十边形",
    12: "十二边形",
}

_KINDS: Tuple[str, str, str, str] = ("sum", "angle", "sides", "diagonal")


def _validate_sides(sides: int) -> int:
    """校验边数：必须是 3 到 100 的整数，bool 不属于数值。"""
    if isinstance(sides, bool) or not isinstance(sides, int):
        raise ValueError("边数必须是整数")
    if sides < MIN_SIDES or sides > MAX_SIDES:
        raise ValueError("边数必须在 %d 到 %d 之间" % (MIN_SIDES, MAX_SIDES))
    return sides


def _validate_angle(angle: float, maximum: float) -> float:
    """校验角度：必须是有限数值，且大于 0、小于 maximum。"""
    if isinstance(angle, bool) or not isinstance(angle, (int, float)):
        raise ValueError("角度必须是数字")
    value = float(angle)
    if not math.isfinite(value):
        raise ValueError("角度必须是有限数值，不允许 NaN 或无穷大")
    if value <= 0.0 or value >= maximum:
        raise ValueError("角度必须大于 0 且小于 %s" % maximum)
    return value


def _validate_count(count: int) -> int:
    """校验题目数量：必须是 1 到 50 的整数。"""
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError("题目数量必须是整数")
    if count < MIN_COUNT or count > MAX_COUNT:
        raise ValueError("题目数量必须在 %d 到 %d 之间" % (MIN_COUNT, MAX_COUNT))
    return count


def _validate_seed(seed: int) -> int:
    """校验随机种子：必须是 0 到 2**31-1 的整数。"""
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("随机种子必须是整数")
    if seed < 0 or seed > MAX_SEED:
        raise ValueError("随机种子必须在 0 到 %d 之间" % MAX_SEED)
    return seed


def name_polygon(sides: int) -> str:
    """返回边数对应的中文多边形名称，如 5 -> 五边形。"""
    n = _validate_sides(sides)
    return _NUM_NAMES.get(n, "%d 边形" % n)


def interior_sum(sides: int) -> int:
    """返回 n 边形内角和：(n-2)×180°。"""
    n = _validate_sides(sides)
    return (n - 2) * 180


def interior_angle(sides: int) -> float:
    """返回正 n 边形每个内角：(n-2)×180°/n。"""
    n = _validate_sides(sides)
    return (n - 2) * 180.0 / n


def exterior_angle(sides: int) -> float:
    """返回正 n 边形每个外角：360°/n。"""
    n = _validate_sides(sides)
    return 360.0 / n


def diagonal_count(sides: int) -> int:
    """返回 n 边形对角线数：n(n-3)/2。"""
    n = _validate_sides(sides)
    return n * (n - 3) // 2


def sides_from_interior(angle: float) -> int:
    """由正多边形每个内角反推边数，用最近整数回代校验。"""
    a = _validate_angle(angle, 180.0)
    n = int(round(360.0 / (180.0 - a)))
    if n < MIN_SIDES or n > MAX_SIDES:
        raise ValueError(
            "该内角 %.4f° 无法对应边数在 %d 到 %d 之间的正多边形" % (a, MIN_SIDES, MAX_SIDES)
        )
    if abs(interior_angle(n) - a) > TOLERANCE:
        raise ValueError("该内角 %.4f° 无法对应整数边数的正多边形" % a)
    return n


def sides_from_exterior(angle: float) -> int:
    """由正多边形每个外角反推边数，用最近整数回代校验。"""
    a = _validate_angle(angle, 120.0)
    n = int(round(360.0 / a))
    if n < MIN_SIDES or n > MAX_SIDES:
        raise ValueError(
            "该外角 %.4f° 无法对应边数在 %d 到 %d 之间的正多边形" % (a, MIN_SIDES, MAX_SIDES)
        )
    if abs(exterior_angle(n) - a) > TOLERANCE:
        raise ValueError("该外角 %.4f° 无法对应整数边数的正多边形" % a)
    return n


def check_match(sides: int, angle: float) -> Tuple[bool, str]:
    """校验给定边数与单个内角是否匹配，容差 1e-6，返回是否匹配及原因。"""
    n = _validate_sides(sides)
    a = _validate_angle(angle, 180.0)
    actual = interior_angle(n)
    diff = abs(actual - a)
    if diff <= TOLERANCE:
        return (
            True,
            "匹配：%s的每个内角约为 %.6f°，与给定 %.6f° 一致（误差 %.6f°）"
            % (name_polygon(n), actual, a, diff),
        )
    return (
        False,
        "不匹配：%s的每个内角约为 %.6f°，与给定 %.6f° 相差 %.6f°，超过容差 1e-6"
        % (name_polygon(n), actual, a, diff),
    )


@dataclass
class Question:
    """一道练习题：kind 为 sum/angle/sides/diagonal 之一。"""

    kind: str
    sides: int
    answer: float
    text: str


def _make_one(kind: str, sides: int) -> Question:
    """按题目类型生成单个 Question。"""
    n = _validate_sides(sides)
    name = name_polygon(n)
    if kind == "sum":
        ans = interior_sum(n)
        return Question("sum", n, float(ans), "%s的内角和是多少度？" % name)
    if kind == "angle":
        ans = interior_angle(n)
        return Question("angle", n, ans, "正%s的每个内角是多少度？" % name)
    if kind == "sides":
        ang = interior_angle(n)
        return Question(
            "sides", n, float(n), "已知正多边形的每个内角为 %.1f°，它的边数是多少？" % ang
        )
    ans = diagonal_count(n)
    return Question("diagonal", n, float(ans), "%s有多少条对角线？" % name)


def make_questions(count: int, seed: int) -> List[Question]:
    """生成 count 道混合题型的练习题，同 seed 结果一致。"""
    n_count = _validate_count(count)
    n_seed = _validate_seed(seed)
    rng = random.Random(n_seed)
    questions = []
    for i in range(n_count):
        kind = _KINDS[i % len(_KINDS)]
        sides = rng.randint(MIN_SIDES, MAX_SIDES)
        questions.append(_make_one(kind, sides))
    return questions


def write_text(path: str, content: str) -> None:
    """以 UTF-8 编码写文件，OSError 转成中文 ValueError。"""
    if not isinstance(path, str) or path == "":
        raise ValueError("输出路径必须是非空字符串")
    try:
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
    except OSError as exc:
        raise ValueError("写入文件失败：%s" % exc)
