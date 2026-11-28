# polygon

[![CI](https://github.com/eastyou/polygon/actions/workflows/ci.yml/badge.svg)](https://github.com/eastyou/polygon/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.9%2B-brightgreen.svg)](pyproject.toml)

polygon 是面向初中数学的「多边形内角和与外角」命令行工具。它围绕四条基本公式设计：n 边形内角和 (n-2)×180°、正 n 边形每个内角 (n-2)×180°/n、外角和恒为 360°、对角线数 n(n-3)/2，并提供练习纸与演示页的 HTML 生成。

## 特性

- 内角和、外角和与对角线数一步求算，输出带完整推导过程。
- 由每个内角或每个外角反推正多边形边数，并用最近整数回代校验。
- 校验边数与单个内角是否匹配，容差 1e-6。
- 生成 A4 练习纸：混合「求内角和」「正多边形单个内角外角」「由内角反推边数」「对角线数」四种题型，可选答案页。
- 生成演示页：内角剖分 SVG（从一顶点引对角线分成 n-2 个三角形）与公式卡片。
- 纯标准库实现，零第三方依赖，Python 3.9 以上即可运行。

## 安装

本项目无需安装第三方依赖，克隆后直接运行：

```bash
python3 -m polygon --help
```

也可用 pip 安装到当前环境（推荐在虚拟环境中进行）：

```bash
pip install .
```

## 使用

```bash
python3 -m polygon sum --sides 5
```

输出：

```
多边形（五边形，5 边）：
内角和 = (5-2)×180° = 540°
外角和 = 360°（任意多边形外角和恒为 360°）
对角线数 = 5×(5-3)/2 = 5
```

```bash
python3 -m polygon interior --sides 6
```

输出：

```
正六边形的每个内角 = (6-2)×180°/6 = 120.0°
每个外角 = 360°/6 = 60.0°（外角和恒为 360°）
```

```bash
python3 -m polygon sides --interior 108
```

输出：

```
由每个内角 108.0000° 反推：n = 360°/(180°-108.0000°) = 5
该正多边形有 5 条边（五边形）。
```

```bash
python3 -m polygon sides --exterior 72
```

输出：

```
由每个外角 72.0000° 反推：n = 360°/72.0000° = 5
该正多边形有 5 条边（五边形）。
```

```bash
python3 -m polygon check --sides 5 --interior 108
```

输出：

```
匹配：五边形的每个内角约为 108.000000°，与给定 108.000000° 一致（误差 0.000000°）
```

```bash
python3 -m polygon diagonal --sides 8
```

输出：

```
八边形（8 边）的对角线数 = 8×(8-3)/2 = 20
```

```bash
python3 -m polygon sheet --count 8 --seed 1 -o sheet.html
python3 -m polygon sheet --count 8 --seed 1 -o sheet.html --answers
python3 -m polygon demo -o demo.html
```

sheet 与 demo 分别生成练习纸与演示页 HTML，可直接用浏览器打开或打印。

### 参数

| 子命令 | 参数 | 说明 |
| --- | --- | --- |
| sum | `--sides` | 边数，3 到 100 的整数 |
| interior | `--sides` | 边数，3 到 100 的整数 |
| sides | `--interior` / `--exterior` | 每个内角（0 到 180）或每个外角（0 到 120），二选一 |
| check | `--sides`、`--interior` | 边数与单个内角，容差 1e-6 |
| diagonal | `--sides` | 边数，3 到 100 的整数 |
| sheet | `--count`、`--seed`、`-o`、`--answers` | 题目数量 1 到 50（默认 8）、随机种子 0 到 2**31-1（默认 1）、输出文件、是否附答案页 |
| demo | `-o` | 输出文件 |

### 退出码

| 退出码 | 含义 |
| --- | --- |
| 0 | 成功 |
| 2 | 输入非法、写文件失败或参数错误 |

## 作为库使用

```python
from polygon import (
    interior_sum,
    interior_angle,
    exterior_angle,
    sides_from_interior,
    sides_from_exterior,
    diagonal_count,
    check_match,
    make_questions,
    render_sheet,
)

interior_sum(5)          # 540
interior_angle(6)        # 120.0
exterior_angle(6)        # 60.0
sides_from_interior(108) # 5
sides_from_exterior(72)  # 5
diagonal_count(8)        # 20
check_match(5, 108)      # (True, "匹配：...")

questions = make_questions(8, seed=1)
html = render_sheet(questions, answers=True)
```

## 开发与测试

项目共 147 个单元测试，覆盖公式正确性、边界输入（0、负数、超范围、bool、NaN、无穷大）、题目的种子可复现性、HTML 可被标准 html.parser 解析以及全部子命令：

```bash
python3 -m unittest discover -s tests -v
```

测试产物全部写入临时目录，不会污染仓库。

## License

[MIT](LICENSE) © 2026 eastyou
