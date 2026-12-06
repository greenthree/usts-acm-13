# 第十三届苏州科技大学程序设计校赛 - 热身赛 (USTS-13RE) 题库

本仓库为 **第十三届苏州科技大学程序设计竞赛（校赛）热身赛** 官方题库与构建工作区。题库基于现代算法竞赛确定性出题工具 **ProbHub (Workspace Schema v1)** 与 **Testlib** 规范构建，包含完整的题目元数据、高质量题面、独立双验标程、错解击杀矩阵、全套测试数据与面向新生的保姆级官方题解。

---

## 目录
- [1. 赛事概况与编号规范](#1-赛事概况与编号规范)
- [2. 项目目录结构](#2-项目目录结构)
- [3. OJ 自动化运维脚本指南](#3-oj-自动化运维脚本指南)
  - [3.1 题目上传同步 (upload_problems_to_oj.py)](#31-题目上传同步-upload_problems_to_ojpy)
  - [3.2 题面对比核验 (diff_problems_with_oj.py)](#32-题面对比核验-diff_problems_with_ojpy)
  - [3.3 测试数据核验 (diff_testcases_with_oj.py)](#33-测试数据核验-diff_testcases_with_ojpy)
  - [3.4 导入比赛 (import_problems_to_contest.py)](#34-导入比赛-import_problems_to_contestpy)
  - [3.5 题号快捷互换 (swap_problem_order.py)](#35-题号快捷互换-swap_problem_orderpy)
- [4. 本地出题与测试工作流 (ProbHub SOP)](#4-本地出题与测试工作流-probhub-sop)
- [5. 题解教学指导理念](#5-题解教学指导理念)

---

## 1. 赛事概况与编号规范

- **赛制规则**：ACM / ICPC 赛制（无测试点分数，以通过题数与用时罚时计分）。
- **题号前缀**：热身赛统一采用 **`USTS-13RE*`** 格式（如 `USTS-13REA`, `USTS-13REB`, ...），序号自 `USTS-13REA` 开篇。
- **团队配置**：与正赛共用 OJ 团队 **Group 1022 (USTS-13)**。上传至 OJ 后，题目后台 ID 自动截取前缀后的字母标识（如 `REA`），在团队前台展示为 `USTS-13REA`。
- **差异比对策略**：所有 diff 工具严格只比对当前本地文件目录中存在的题目，不会将正赛题目误判为热身赛缺失。

---

## 2. 项目目录结构

```text
contests/warmup/
├── .probhub/                 # ProbHub 赛事全局配置（题序、Typst 排版源）
│   └── workspace.yaml
├── scripts/                  # 题库自动化运维脚本
│   ├── upload_problems_to_oj.py      # 核心上传脚本（支持新建、更新、ACM 赛制数据包上传）
│   ├── diff_problems_with_oj.py      # 核心对比脚本（本地题面与 OJ 题面深度 diff）
│   ├── diff_testcases_with_oj.py     # 核心数据对比脚本（本地与远端测试数据哈希与清单 diff）
│   ├── import_problems_to_contest.py # 核心导入脚本（团队题库题目一键导入比赛）
│   ├── swap_problem_order.py         # 核心题号交换脚本（本地题号与目录全量原子置换）
│   └── automation_common.py          # 通用网络交互、并发锁与交付日志模块
├── upload_problems_to_oj.py      # 根目录快捷启动脚本（一键上传同步）
├── diff_problems_with_oj.py        # 根目录快捷启动脚本（一键题面对比）
├── diff_testcases_with_oj.py       # 根目录快捷启动脚本（一键测试数据核验）
├── import_problems_to_contest.py   # 根目录快捷启动脚本（一键题目导入比赛）
├── swap_problem_order.py           # 根目录快捷启动脚本（一键快捷交换题号）
├── Solution/                 # 官方保姆级题解（通俗语法精讲、C++ 与 Python 双语实现）
│   ├── USTS-13REA.md
│   └── ...
├── typst-statement/          # 打印版竞赛手册 Typst 排版资源
│   ├── fonts/
│   ├── lib.typ
│   ├── school-badge.png
│   └── 热身赛/
├── AGENTS.md                 # 出题规范指南与 Agent 协作纪律
├── README.md                 # 项目人类可读指南（本文档）
└── USTS-13RE*/               # 单题工程目录（如 USTS-13REA）
    ├── probhub.yaml          # 单题配置：时空限制、评测模式、期望矩阵、数据 recipes
    ├── problem.md            # 纯净题面 Markdown（描述、输入、输出、样例解释提示）
    ├── data.zip              # 平铺打包好的测试数据归档（sample + secret）
    ├── code/                 # 题目源码
    │   ├── validator.cpp     # Testlib 输入格式校验器
    │   ├── inmaker.cpp       # Testlib 随机/极值数据生成器
    │   ├── std.cpp           # 主标程
    │   ├── std2.cpp          # 独立第二标程（对拍与差分验证）
    │   └── wrong*.cpp        # 定向击杀的错解模型
    └── data/
        ├── sample/           # 样例输入输出（1.in, 1.ans, 2.in, 2.ans ...）
        └── secret/           # 隐藏测试点数据（由 recipes 自动生成）
```

---

## 3. OJ 自动化运维脚本指南

所有脚本均位于 `scripts/` 目录，在根目录下也提供了快捷代理脚本，可直接在仓库根目录调用。
运行前请确保配置了 OJ 管理员环境变量：
```powershell
$env:OJ_USERNAME="your_admin_username"
$env:OJ_PASSWORD="your_admin_password"
```

### 3.1 题目上传同步 (upload_problems_to_oj.py)
自动将本地题目配置、Markdown 题面、样例以及平铺测试数据包 `data.zip` 上传至 OJ 团队：
```powershell
python upload_problems_to_oj.py --dry-run          # 演练检测本地所有热身赛题目
python upload_problems_to_oj.py -p REA             # 上传单题 USTS-13REA
python upload_problems_to_oj.py --update -p REA    # 覆盖更新已发布的题目
python upload_problems_to_oj.py --check-only       # 仅检查线上发布状态
```

### 3.2 题面对比核验 (diff_problems_with_oj.py)
对本地题面和 OJ 线上题面进行字段级比对，自动识别标题、时空限制、描述、输入、输出、样例及提示差异：
```powershell
python diff_problems_with_oj.py                    # 比对本地当前目录存在的所有题目
python diff_problems_with_oj.py -p REA             # 仅比对 USTS-13REA
python diff_problems_with_oj.py -w                 # 忽略空白行与行尾空格
python diff_problems_with_oj.py -q                 # 简略摘要模式
python diff_problems_with_oj.py --html diff.html   # 生成独立可视化 HTML 报告
```
> [!NOTE]
> 本脚本仅比对本地当前目录存在的题目，不会将正赛题目作为“本地缺失”上报。

### 3.3 测试数据核验 (diff_testcases_with_oj.py)
校验本地测试数据与 OJ 远端测试数据包的一致性：
```powershell
python diff_testcases_with_oj.py                   # 全量深度校验本地与远端测试数据
python diff_testcases_with_oj.py -p REA            # 仅校验 USTS-13REA
python diff_testcases_with_oj.py -q                # 快速秒级清单核对
python diff_testcases_with_oj.py -w                # 忽略换行符与末尾空白差异
```

### 3.4 导入比赛 (import_problems_to_contest.py)
一键将团队中的热身赛题目导入至指定比赛（自动设置展示题号为 A, B, C...）：
```powershell
python import_problems_to_contest.py --cid <CID> -p REA      # 导入单题 USTS-13REA
python import_problems_to_contest.py --cid <CID>            # 增量自动导入所有热身赛题目
```

### 3.5 题号快捷互换 (swap_problem_order.py)
支持原子化交换两道或多道题目的本地题号、目录名、配置及题解：
```powershell
python swap_problem_order.py --list                # 列出当前所有热身赛题目
python swap_problem_order.py REA REB               # 互换题目 REA 与 REB
```

---

## 4. 本地出题与测试工作流 (ProbHub SOP)

每道热身赛题目的创建与验证必须严格遵循九步标准流水线：
1. **创建题目骨架**：`probhub new USTS-13REA --name "题目名" --judge standard`
2. **编写规范源**：完善 `problem.md`、`probhub.yaml` 及 `code/` 源码（`validator.cpp`, `std.cpp`, `std2.cpp`, `inmaker.cpp`, `wrong*.cpp`）。
3. **静态格式检查**：`probhub lint USTS-13REA`
4. **样例自洽性核对**：`probhub sample-check USTS-13REA --no-cache`
5. **自动化生成与验证数据**：`probhub gen USTS-13REA --apply`
6. **沙箱完整评测**：`probhub judge USTS-13REA --no-cache`
7. **差分对拍测试**：`probhub stress USTS-13REA --rounds 100 --seed 12345`
8. **平铺打包数据**：`Compress-Archive -Path USTS-13REA\data\sample\*, USTS-13REA\data\secret\* -DestinationPath USTS-13REA\data.zip -Force`
9. **登记官方题解**：在 `Solution/USTS-13REA.md` 撰写面向大一新生的教学型题解。

> [!IMPORTANT]
> - 出题完成标志为 sandbox judge 与 stress 对拍通过后生成根目录 `data.zip`，**严禁生成 DOMjudge 比赛包（无需 probhub build/package）**。
> - 所有题目对末行换行具备天然容差，不强求在最后一行输出后换行。

---

## 5. 题解教学指导理念

所有官方题解统一存放在 `Solution/` 目录下（按 `USTS-13RE*.md` 命名）。面向大一入门新生：
- **返璞归真，回归简单语法本身**：坚决杜绝快读快写（`ios::sync_with_stdio`、`getchar` 快读等）及花里胡哨语法。
- **直观朴素的标准输入输出**：C++ 使用 `cin >> ...;` 和 `cout << ... << endl;`，头文件用 `#include<bits/stdc++.h>`，大括号必须换行；Python 使用 `input()` 和 `print()`。
- **通俗语法精讲**：耐心解释头文件、输入输出及变量类型含义，帮助零基础新生扎实起步。
