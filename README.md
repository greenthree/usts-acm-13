<div align="center">

# 第十三届苏州科技大学程序设计竞赛官方归档仓库

**13th Suzhou University of Science and Technology Collegiate Programming Contest (USTSCPC-13)**

![Rules](https://img.shields.io/badge/Rules-ACM%2FICPC-0061AE?style=flat-square)
![Problems](https://img.shields.io/badge/Problems-13%20Formal%20%2B%204%20Warmup-19BE6B?style=flat-square)
![Toolchain](https://img.shields.io/badge/Toolchain-ProbHub%20v1%20%2B%20Testlib-2D8CF0?style=flat-square)
![Privacy](https://img.shields.io/badge/Privacy-Sanitized-informational?style=flat-square)

</div>

本仓库为 **第十三届苏州科技大学程序设计竞赛（USTSCPC-13）** 官方项目归档，涵盖 **正式赛与热身赛全套题库**、**面向新生的官方题解与讲评幻灯片**、**LaTeX 参赛手册** 以及 **OJ 自动化运维与赛务工具**。

> **隐私与脱敏声明**：本仓库已做全面脱敏处理，**不包含**任何选手姓名、学号、手机号、报名表、座位表、测试/管理员凭据或本地运行日志。

---

## 仓库结构

```text
usts-acm-13/
├── contests/                           # 赛事题库与官方题解（ProbHub Schema v1 工作区）
│   ├── formal/                         # 正式赛题库（USTS-13A ~ USTS-13M）
│   │   ├── USTS-13A/ ~ USTS-13M/       # 题面、probhub.yaml、标程/错解/校验器、测试数据及 data.zip
│   │   ├── Solution/                   # 官方题解（Markdown + Beamer 讲评幻灯片源码）
│   │   ├── scripts/                    # OJ 上传、题面/数据核验、题号调整与并发压测脚本
│   │   ├── AGENTS.md                   # 正式赛出题与题解规范
│   │   └── README.md                   # 正式赛题库与运维脚本详尽文档
│   └── warmup/                         # 热身赛题库（USTS-13REA ~ USTS-13RED）
│       ├── USTS-13REA/ ~ USTS-13RED/   # 题面、配置、源码与测试数据
│       ├── Solution/                   # 热身赛题解与讲评幻灯片源码
│       ├── scripts/                    # 热身赛自动化运维脚本
│       ├── AGENTS.md                   # 热身赛出题规范
│       └── README.md                   # 热身赛题库文档
├── docs/                               # 赛事文档、参赛手册与题解 PDF
│   ├── manuals/
│   │   ├── 13th-ustscpc/               # 第十三届校赛参赛手册（XeLaTeX 源码与成品 PDF）
│   │   ├── 2027-gplt-selection/        # 2027 天梯赛选拔赛参赛手册（XeLaTeX 源码与成品 PDF）
│   │   ├── references/                 # 排版参考手册
│   │   └── README.md                   # 手册目录索引与编译指南
│   └── solutions/                      # 赛后官方讲评题解 PDF
│       ├── usts-13-solution.pdf        # 正式赛题解讲评 PDF
│       └── usts-13RE-solution.pdf      # 热身赛题解讲评 PDF
├── tools/                              # 赛务辅助工具
│   └── seat-cards/                     # 赛场座位牌 PDF 批量生成工具（含脱敏示例数据）
├── .gitignore
└── README.md
```

---

## 赛题总览

### 正式赛（`contests/formal/`）

共 13 道题目，采用标准 ACM / ICPC 赛制。讲评题解 PDF 见 [usts-13-solution.pdf](docs/solutions/usts-13-solution.pdf)。

| 题号 | 题目名称 | 评测模式 | 时间限制 | 内存限制 | 题目目录 | 官方题解 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `USTS-13A` | 秒数拆分 | Standard | 1.0 s | 256 MB | [查看题目](contests/formal/USTS-13A/) | [题解](contests/formal/Solution/USTS-13A.md) |
| `USTS-13B` | 三数居中 | Standard | 1.0 s | 256 MB | [查看题目](contests/formal/USTS-13B/) | [题解](contests/formal/Solution/USTS-13B.md) |
| `USTS-13C` | 相邻去重 | Standard | 1.0 s | 256 MB | [查看题目](contests/formal/USTS-13C/) | [题解](contests/formal/Solution/USTS-13C.md) |
| `USTS-13D` | 阈值统计 | Standard | 1.0 s | 256 MB | [查看题目](contests/formal/USTS-13D/) | [题解](contests/formal/Solution/USTS-13D.md) |
| `USTS-13E` | 最优序列匹配（Easy Version） | Standard | 2.0 s | 256 MB | [查看题目](contests/formal/USTS-13E/) | [题解](contests/formal/Solution/USTS-13E.md) |
| `USTS-13F` | 双生质数 | Standard | 2.0 s | 256 MB | [查看题目](contests/formal/USTS-13F/) | [题解](contests/formal/Solution/USTS-13F.md) |
| `USTS-13G` | 截断和 | Standard | 2.0 s | 256 MB | [查看题目](contests/formal/USTS-13G/) | [题解](contests/formal/Solution/USTS-13G.md) |
| `USTS-13H` | 最小数位和 | Standard | 1.0 s | 256 MB | [查看题目](contests/formal/USTS-13H/) | [题解](contests/formal/Solution/USTS-13H.md) |
| `USTS-13I` | 最小直角三角形 | SPJ | 1.0 s | 256 MB | [查看题目](contests/formal/USTS-13I/) | [题解](contests/formal/Solution/USTS-13I.md) |
| `USTS-13J` | 限步迷宫 | Standard | 2.0 s | 256 MB | [查看题目](contests/formal/USTS-13J/) | [题解](contests/formal/Solution/USTS-13J.md) |
| `USTS-13K` | 最优序列匹配（Hard Version） | Standard | 2.0 s | 256 MB | [查看题目](contests/formal/USTS-13K/) | [题解](contests/formal/Solution/USTS-13K.md) |
| `USTS-13L` | 数字重构 | Standard | 2.0 s | 256 MB | [查看题目](contests/formal/USTS-13L/) | [题解](contests/formal/Solution/USTS-13L.md) |
| `USTS-13M` | 收束灯带 | Standard | 2.0 s | 256 MB | [查看题目](contests/formal/USTS-13M/) | [题解](contests/formal/Solution/USTS-13M.md) |

### 热身赛（`contests/warmup/`）

共 4 道题目，用于赛前熟悉评测系统环境。讲评题解 PDF 见 [usts-13RE-solution.pdf](docs/solutions/usts-13RE-solution.pdf)。

| 题号 | 题目名称 | 评测模式 | 时间限制 | 内存限制 | 题目目录 | 官方题解 |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| `USTS-13REA` | 气球去哪了？ | Standard | 1.0 s | 256 MB | [查看题目](contests/warmup/USTS-13REA/) | [题解](contests/warmup/Solution/USTS-13REA.md) |
| `USTS-13REB` | 每日一题打卡 | Standard | 1.0 s | 256 MB | [查看题目](contests/warmup/USTS-13REB/) | [题解](contests/warmup/Solution/USTS-13REB.md) |
| `USTS-13REC` | 小球融合 | Standard | 1.0 s | 256 MB | [查看题目](contests/warmup/USTS-13REC/) | [题解](contests/warmup/Solution/USTS-13REC.md) |
| `USTS-13RED` | 装箱计划 | Standard | 1.0 s | 256 MB | [查看题目](contests/warmup/USTS-13RED/) | [题解](contests/warmup/Solution/USTS-13RED.md) |

---

## 模块使用指南

### 1. 题目验证与 OJ 同步

进入对应赛事工作区（`contests/formal/` 或 `contests/warmup/`）即可直接运行 ProbHub 校验或运维脚本（详见各子目录 `README.md`）：

```powershell
cd contests/formal

# ProbHub 本地校验与对拍
probhub lint USTS-13A
probhub judge USTS-13A --no-cache
probhub stress USTS-13A --rounds 100 --seed 12345

# OJ 同步脚本（需先设置 OJ_USERNAME 与 OJ_PASSWORD 环境变量）
python scripts/upload_problems_to_oj.py --dry-run
```

> 压测脚本 `scripts/run_contest_test.py` 需通过环境变量 `TEST_ACCOUNT_{1..6}_USER` 与 `TEST_ACCOUNT_{1..6}_PASS` 提供测试账号，严禁硬编码密码。

### 2. 参赛手册排版

所有手册源码与资源均位于 [docs/manuals/](docs/manuals/)，参见 [手册索引与编译说明](docs/manuals/README.md)。

### 3. 赛场座位牌工具

座位牌生成脚本位于 [tools/seat-cards/](tools/seat-cards/)，参见 [座位牌工具说明](tools/seat-cards/README.md)。
