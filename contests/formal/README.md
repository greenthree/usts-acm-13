# 第十三届苏州科技大学程序设计校赛 (USTS-13) 题库

本仓库为 **第十三届苏州科技大学程序设计竞赛（校赛）** 官方题库与构建工作区。题库基于现代算法竞赛确定性出题工具 **ProbHub (Workspace Schema v1)** 与 **Testlib** 规范构建，包含完整的题目元数据、高质量题面、独立双验标程、错解击杀矩阵、全套测试数据与面向新生的保姆级官方题解。

---

## 目录
- [1. 题目一览表](#1-题目一览表)
- [2. 项目目录结构](#2-项目目录结构)
- [3. OJ 自动化上传脚本使用指南](#3-oj-自动化上传脚本使用指南)
  - [3.1 核心功能](#31-核心功能)
  - [3.2 环境准备与账号配置](#32-环境准备与账号配置)
  - [3.3 常用调用场景与命令示例](#33-常用调用场景与命令示例)
  - [3.4 完整命令行参数表](#34-完整命令行参数表)
  - [3.5 核心机制与避坑要点](#35-核心机制与避坑要点)
- [4. 本地仓库与 OJ 题面对比工具 (diff_problems_with_oj.py)](#4-本地仓库与-oj-题面对比工具-diff_problems_with_ojpy)
  - [4.1 核心特性](#41-核心特性)
  - [4.2 常用调用场景与命令示例](#42-常用调用场景与命令示例)
  - [4.3 完整命令行参数表](#43-完整命令行参数表)
- [5. 本地仓库与 OJ 测试数据比对工具 (diff_testcases_with_oj.py)](#5-本地仓库与-oj-测试数据比对工具-diff_testcases_with_ojpy)
  - [5.1 ACM 赛制设计理念](#51-acm-赛制设计理念)
  - [5.2 核心特性与诊断机制](#52-核心特性与诊断机制)
  - [5.3 常用调用场景与命令示例](#53-常用调用场景与命令示例)
  - [5.4 完整命令行参数表](#54-完整命令行参数表)
- [6. 团队题目导入比赛工具 (import_problems_to_contest.py)](#6-团队题目导入比赛工具-import_problems_to_contestpy)
  - [6.1 核心特性](#61-核心特性)
  - [6.2 常用调用场景与命令示例](#62-常用调用场景与命令示例)
  - [6.3 完整命令行参数表](#63-完整命令行参数表)
- [7. 本地题目编号快捷交换工具 (swap_problem_order.py)](#7-本地题目编号快捷交换工具-swap_problem_orderpy)
  - [7.1 核心特性](#71-核心特性)
  - [7.2 常用调用场景与命令示例](#72-常用调用场景与命令示例)
  - [7.3 完整命令行参数表](#73-完整命令行参数表)
  - [7.4 协同工作建议](#74-协同工作建议)
- [8. 本地出题与测试工作流 (ProbHub SOP)](#8-本地出题与测试工作流-probhub-sop)
- [9. 题解教学指导理念](#9-题解教学指导理念)

---

## 1. 题目一览表

本次比赛采用 **ACM / ICPC 赛制**（无测试点分数，以通过题数与用时罚时计分），共设 13 道题目（题号从 `USTS-13A` 至 `USTS-13M`），难度梯度平滑：

| 题号 | 题目名称 | 评测类型 | 时间限制 | 内存限制 | 题面与配置 | 官方题解 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **USTS-13A** | 秒数拆分 | Standard | 1.0 s | 256 MB | [USTS-13A/](USTS-13A/) | [Solution/USTS-13A.md](Solution/USTS-13A.md) |
| **USTS-13B** | 三数居中 | Standard | 1.0 s | 256 MB | [USTS-13B/](USTS-13B/) | [Solution/USTS-13B.md](Solution/USTS-13B.md) |
| **USTS-13C** | 相邻去重 | Standard | 1.0 s | 256 MB | [USTS-13C/](USTS-13C/) | [Solution/USTS-13C.md](Solution/USTS-13C.md) |
| **USTS-13D** | 阈值统计 | Standard | 1.0 s | 256 MB | [USTS-13D/](USTS-13D/) | [Solution/USTS-13D.md](Solution/USTS-13D.md) |
| **USTS-13E** | 最优序列匹配（Easy Version） | Standard | 2.0 s | 256 MB | [USTS-13E/](USTS-13E/) | [Solution/USTS-13E.md](Solution/USTS-13E.md) |
| **USTS-13F** | 双生质数 | Standard | 2.0 s | 256 MB | [USTS-13F/](USTS-13F/) | [Solution/USTS-13F.md](Solution/USTS-13F.md) |
| **USTS-13G** | 截断和 | Standard | 2.0 s | 256 MB | [USTS-13G/](USTS-13G/) | [Solution/USTS-13G.md](Solution/USTS-13G.md) |
| **USTS-13H** | 最小数位和 | Standard | 1.0 s | 256 MB | [USTS-13H/](USTS-13H/) | [Solution/USTS-13H.md](Solution/USTS-13H.md) |
| **USTS-13I** | 最小直角三角形 | SPJ | 1.0 s | 256 MB | [USTS-13I/](USTS-13I/) | [Solution/USTS-13I.md](Solution/USTS-13I.md) |
| **USTS-13J** | 限步迷宫 | Standard | 2.0 s | 256 MB | [USTS-13J/](USTS-13J/) | [Solution/USTS-13J.md](Solution/USTS-13J.md) |
| **USTS-13K** | 最优序列匹配（Hard Version） | Standard | 2.0 s | 256 MB | [USTS-13K/](USTS-13K/) | [Solution/USTS-13K.md](Solution/USTS-13K.md) |
| **USTS-13L** | 数字重构 | Standard | 2.0 s | 256 MB | [USTS-13L/](USTS-13L/) | [Solution/USTS-13L.md](Solution/USTS-13L.md) |
| **USTS-13M** | 收束灯带 | Standard | 2.0 s | 256 MB | [USTS-13M/](USTS-13M/) | [Solution/USTS-13M.md](Solution/USTS-13M.md) |

---

## 2. 项目目录结构

```text
contests/formal/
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
│   ├── USTS-13A.md
│   └── ...
├── typst-statement/          # 打印版竞赛手册 Typst 排版资源
├── AGENTS.md                 # 出题规范指南与 Agent 协作纪律
├── README.md                 # 项目人类可读指南（本文档）
└── USTS-13*/                 # 单题工程目录（如 USTS-13A）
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

## 3. OJ 自动化上传脚本使用指南

为了快速将本地编写、测试完毕的题目部署到在线评测系统，仓库提供了自动化同步脚本 `upload_problems_to_oj.py`。

### 3.1 核心功能
1. **自动登录与会话维护**：通过账号密码调用 OJ 管理员登录接口，管理认证 Token；
2. **题面智能解析**：自动解析 `problem.md` 的 Markdown 结构，分离题面描述、输入描述、输出描述与样例解释提示；
3. **样例自动定位与绑定**：遵从最新题面规范，直接从各题 `data/sample/` 目录下提取样例并按自然数字序号排序，组装为 OJ 评测样例卡片；
4. **测试数据自动打包与上传**：校验并上传各题根目录的 `data.zip`，自动将 100 分总分均匀分配至每个测试点；
5. **支持 SPJ / 特判题**：遇到 `custom` 题目时，自动加载 `code/` 下的 C++ Checker 并在服务端完成预编译；
6. **安全保护与审计**：包含演练模式（Dry-Run）、远程存在性检查（Check-Only）、OS 级独占锁防并发、以及网络中断保护日志（Journal）。

---

### 3.2 环境准备与账号配置

#### 1. 安装 Python 依赖
脚本依赖 Python 3.8+ 及通用网络与 YAML 库：
```powershell
pip install requests pyyaml
```

#### 2. 设置环境变量
脚本执行时需要读取具备题目管理员权限的账号信息。建议通过环境变量配置：

- **Windows PowerShell**:
  ```powershell
  $env:OJ_USERNAME = "你的管理员用户名"
  $env:OJ_PASSWORD = "你的管理员密码"
  $env:OJ_GID      = "1022"  # 默认团队 ID，通常无需更改
  ```

- **Windows CMD**:
  ```cmd
  set OJ_USERNAME=你的管理员用户名
  set OJ_PASSWORD=你的管理员密码
  set OJ_GID=1022
  ```

- **Linux / macOS Bash**:
  ```bash
  export OJ_USERNAME="你的管理员用户名"
  export OJ_PASSWORD="你的管理员密码"
  export OJ_GID=1022
  ```

---

### 3.3 常用调用场景与命令示例

在项目根目录下，直接使用 `python upload_problems_to_oj.py`（或 `python scripts/upload_problems_to_oj.py`）即可：

#### 场景 1：本地校验与演练（推荐，不发起真实上传）
在第一次运行或修改题目后，使用 `--dry-run` 验证题面、配置、测试点平铺打包与样例是否完全合规：
```powershell
# 对所有本地题目进行演练验证
python upload_problems_to_oj.py --dry-run

# 仅演练验证特定题目（如 USTS-13A 和 USTS-13B）
python upload_problems_to_oj.py --dry-run -p A B
```

#### 场景 2：上传指定单道或多道新题目
指定 `-p`（或 `--problem`），可传入完整编号（如 `USTS-13A`）或简写后缀（如 `A`、`B`、`C`）：
```powershell
# 上传 A 题
python upload_problems_to_oj.py -p A

# 同时上传 H 题、I 题、J 题
python upload_problems_to_oj.py -p H I J
```

#### 场景 3：全量扫描并上传所有缺失题目
不指定 `-p` 时，脚本会自动扫描本地所有 `USTS-13*` 目录，并与线上团队已有题目比对，**自动跳过已存在的题目**，仅上传新增题目：
```powershell
python upload_problems_to_oj.py
```

#### 场景 4：覆盖更新线上已有题目（`--update`）
当修改了题面描述、时空限制、样例或测试数据，需要同步更新线上已发布的题目时，添加 `--update` 参数：
```powershell
# 强制覆盖更新 USTS-13A
python upload_problems_to_oj.py --update -p A

# 强制覆盖更新全量本地题目
python upload_problems_to_oj.py --update
```

#### 场景 5：CI / 检查线上题目是否齐全（`--check-only`）
仅查询团队远程已有题目列表并与本地核对。若发现线上缺少题目，输出提示并在控制台返回退出码 `2`，适合集成在自动化流水线中：
```powershell
python upload_problems_to_oj.py --check-only
```

---

### 3.4 完整命令行参数表

| 参数名 | 简写 | 默认值 | 作用与说明 |
| :--- | :---: | :---: | :--- |
| `--problem` / `--problems` | `-p` | 无 | 指定要处理的题目，支持多值。可写 `A`、`B` 或 `USTS-13A`。不指定则处理全量本地题目。 |
| `--dry-run` | 无 | `False` | **演练模式**。仅执行本地文件格式与语法检查，不上传数据、不修改远程题目。 |
| `--update` | 无 | `False` | **更新模式**。允许覆盖更新线上已存在的题目。不加该参数时遇到已存在题目会自动跳过。 |
| `--check-only` | 无 | `False` | **检查模式**。只检查 OJ 是否缺失题目，不上传。有缺失题时退出码为 2。 |
| `--gid` | 无 | `1022` | 目标团队 ID（默认 `1022`，对应团队简称 `USTS-13`）。 |
| `--workspace` | 无 | 项目根目录 | 指定题库工作区根目录路径，默认为脚本所在工作区。 |
| `--help` | `-h` | 无 | 显示命令行帮助信息。 |

---

### 3.5 核心机制与避坑要点

1. **样例查找规则 (`data/sample/`)**：
   - 题面 `problem.md` 中**不再包含**样例输入输出代码块，仅在“提示”中保留样例解释；
   - 脚本会自动检索 `USTS-13*/data/sample/` 目录下的所有 `*.in` 输入文件，并寻找同名的 `*.ans`（或 `*.out`）；
   - 文件名排序采用自然数排序算法（保证 `1.in`, `2.in`, `10.in` 顺序严格正确，绝不发生字典序错位）。
2. **测试数据压缩包 (`data.zip`) 平铺规则**：
   - 上传前必须确保题目根目录已生成 `data.zip`；
   - **压缩包内部必须平铺所有的 sample 与 secret 测试点**，解压后直接为 `1.in`、`1.ans`、`rand01.in` 等文件，**严禁在压缩包内出现 `sample/` 或 `secret/` 子文件夹**。
3. **并发独占锁**：
   - 脚本运行时会在 `.automation/run.lock` 上获取系统文件锁，防止多人或多个终端同时上传引发数据覆盖与竞态。
4. **日志追踪**：
   - 所有上传与检查记录会自动同步追加写入 `logs/problem_upload.log`。

---

## 4. 本地仓库与 OJ 题面对比工具 (diff_problems_with_oj.py)

为了便于在赛前核验题面一致性、快速审查线上题面与本地 Markdown/样例是否存在偏差，仓库提供了深度 diff 工具 `diff_problems_with_oj.py`。

### 4.1 核心特性
1. **全维度深层对比**：覆盖题目名称、时空限制、题面描述（Description）、输入描述（Input）、输出描述（Output）、提示/样例解释（Hint）以及评测样例（Examples）；
2. **类 Git Diff 彩色高亮**：终端中以红绿色彩直观展示远程与本地的增删差异（`--- OJ 远程` / `+++ 本地仓库`）；
3. **样例结构化展开对比**：自动将 XML 格式的 `<input>...</input><output>...</output>` 拆解为可读的输入输出块，对比更直观；
4. **字段过滤与空白忽略**：支持仅比对指定章节（如 `-f desc hint`）或忽略行尾多余空白（`-w`）；
5. **离线 HTML 报告**：支持导出美观的网页版 Diff 报告（`--html diff.html`），方便团队离线审查与归档；
6. **规范退出码**：比对完全一致返回 `0`，发现差异或缺题返回 `1`，便于集成到自动化 CI 检查流程。

---

### 4.2 常用调用场景与命令示例

在项目根目录下，直接使用 `python diff_problems_with_oj.py` 即可：

#### 场景 1：全量题目一致性审查
比对本地所有候选题目与 OJ 线上团队题目的差异：
```powershell
python diff_problems_with_oj.py
```

#### 场景 2：单题或指定多题比对
```powershell
# 仅比对 A 题
python diff_problems_with_oj.py -p A

# 同时比对 A、B、C 三道题
python diff_problems_with_oj.py -p A B C
```

#### 场景 3：简略摘要模式（类似 git status）
快速查看所有题目的一致性状态汇总表格，不展开冗长的每行 diff：
```powershell
python diff_problems_with_oj.py -q
```

#### 场景 4：针对性字段比对（过滤字段）
仅比对题面描述（desc）与提示（hint），或仅比对时空限制（meta/limits）：
```powershell
# 仅比对题面与提示
python diff_problems_with_oj.py -f desc hint

# 仅比对时空限制
python diff_problems_with_oj.py -f meta
```

#### 场景 5：忽略行尾空白与空行差异
```powershell
python diff_problems_with_oj.py -w
```

#### 场景 6：导出离线 HTML 网页审查报告
生成包含差异高亮卡片和汇总统计的独立 HTML 文件：
```powershell
python diff_problems_with_oj.py --html diff_report.html
```

---

### 4.3 完整命令行参数表

| 参数名 | 简写 | 默认值 | 作用与说明 |
| :--- | :---: | :---: | :--- |
| `--problem` / `--problems` | `-p` | 无 | 指定要比对的题目（如 `A`、`B` 或 `USTS-13A`）。不指定则比对全量题目。 |
| `--field` | `-f` | 全部 | 指定比对的字段，支持 `desc`、`input`、`output`、`hint`、`meta`、`examples`。 |
| `--brief` | `-q` | `False` | **简短模式**。仅输出汇总表格，不展开每行 unified diff 详情。 |
| `--ignore-whitespace` | `-w` | `False` | 比对时忽略每行行尾空白字符及空行差异。 |
| `--context` | `-C` | `3` | 设置 unified diff 差异上下文展示行数。 |
| `--color` | 无 | 自动检测 | 强制开启终端彩色高亮输出。 |
| `--no-color` | 无 | `False` | 禁用终端彩色输出。 |
| `--html` | 无 | 无 | 指定输出路径，生成美观的 HTML 网页版 diff 报告。 |
| `--gid` | 无 | `1022` | 目标团队 ID（默认 `1022`）。 |
| `--workspace` | 无 | 项目根目录 | 指定工作区根目录路径。 |

---

## 5. 本地仓库与 OJ 测试数据比对工具 (diff_testcases_with_oj.py)

为了确保本地 `data.zip`（或 `data/` 目录）生成的测试点与 OJ 远端实际评测数据完全吻合，避免选手在线评测时发生意外分歧，仓库提供了专用的测试数据核验脚本 `diff_testcases_with_oj.py`。

### 5.1 ACM 赛制设计理念
- **无 score 概念**：本次校赛为标准 ACM/ICPC 赛制（通过制与罚时制），**不设测试点部分分 (score)**。
- **纯粹性核验**：脚本完全剔除任何分值比对逻辑，全神贯注于**测试点输入输出文件完整性、成对性以及数据内容本身的逐字节一致性**。

### 5.2 核心特性与诊断机制
1. **双重核验模式**：
   - **秒级快速模式 (`--quick` / `-q`)**：仅调用接口核对测试点文件名清单与数量，不下载大体积 zip 包；
   - **全量深度模式 (默认)**：流式下载远端测试数据包，逐文件执行 SHA-256 完整哈希比对。
2. **智能语义与容差诊断**：
   - 当某个测试点哈希不一致时，自动检测是**纯 CRLF / LF 换行符差异**还是**行尾空白容差差异**；
   - 对真实数据差异，精确报告首个不同行号、不同列偏移与预览片段。
3. **数据包导出归档 (`--export-remote`)**：支持一键将线上数据包解包导出至本地目录。
4. **标准退出码**：全部数据一致返回 `0`，发现差异或缺失返回 `1`，发生异常返回 `2`。

---

### 5.3 常用调用场景与命令示例

在项目根目录下直接运行：

```powershell
# 1. 全量深度校验本地与远端测试数据 (默认模式，逐文件 SHA-256 对比)
python diff_testcases_with_oj.py

# 2. 快速秒级检查全量题目测试点清单 (不下载测试包，仅核验文件名与总点数)
python diff_testcases_with_oj.py -q

# 3. 仅核验指定单道或多道题目
python diff_testcases_with_oj.py -p A
python diff_testcases_with_oj.py -p A B C

# 4. 忽略纯 CRLF/LF 换行符与末尾空白差异
python diff_testcases_with_oj.py -w

# 5. 简略摘要模式 (仅打印结果表格)
python diff_testcases_with_oj.py --brief

# 6. 导出远端下载的测试包到本地指定文件夹
python diff_testcases_with_oj.py --export-remote ./remote_cases/
```

---

### 5.4 完整命令行参数表

| 参数名 | 简写 | 默认值 | 作用与说明 |
| :--- | :---: | :---: | :--- |
| `--problem` / `--problems` | `-p` | 无 | 指定要比对的题目（如 `A`、`B` 或 `USTS-13A`）。不指定则比对全量题目。 |
| `--quick` | `-q` | `False` | **快速模式**。仅通过接口比对测试点文件名清单，不下载测试包。 |
| `--ignore-whitespace` | `-w` | `False` | 比对时忽略 CRLF/LF 换行符与末尾空白差异。 |
| `--brief` | 无 | `False` | 简短模式：仅输出表格摘要，不展开具体测试点差异明细。 |
| `--export-remote` | 无 | 无 | 将远端下载的测试包解包导出至指定目录。 |
| `--color` | 无 | 自动检测 | 强制开启终端彩色高亮输出。 |
| `--no-color` | 无 | `False` | 禁用终端彩色输出。 |
| `--gid` | 无 | `1022` | 目标团队 ID（默认 `1022`）。 |
| `--workspace` | 无 | 项目根目录 | 指定工作区根目录路径。 |

---

## 6. 团队题目导入比赛工具 (import_problems_to_contest.py)

为了方便将团队（Group 1022）题库中准备就绪的题目快速、准确地批量或单道导入至指定的比赛（如 [Contest 1091](https://usts.fun/contest/1091)），仓库提供了专用的比赛题目导入脚本 `import_problems_to_contest.py`。

### 6.1 核心特性
1. **智能比赛定位**：支持直接传入纯比赛 ID（如 `-c 1091`）或比赛完整 URL（如 `-c https://usts.fun/contest/1091`），自动提取并解析；
2. **灵活导入模式**：
   - **单题/多题导入**：指定 `-p L` 或 `-p USTS-13L`，导入指定题目；
   - **全量增量导入**：不传 `-p` 时，自动对比比赛当前题单与团队题库，自动将所有尚未加入比赛的题目批量导入；
3. **展示题号自动对齐**：默认自动将 `USTS-13*` 后缀英文字母映射为比赛展示题号（`A`, `B`, `C`, ...），亦支持 `--display-id` 手工指定；
4. **防重复与冲突检测**：自动跳过比赛中已存在的题目，遇题号被占用时安全告警；
5. **对齐状态检查 (`--check`)**：快速核验比赛当前题单与团队题库，输出对照表格。

---

### 6.2 常用调用场景与命令示例

在项目根目录下直接运行：

```powershell
# 1. 检查比赛 1091 当前题目与团队题库的对齐状态
python import_problems_to_contest.py --check
# 或传入比赛链接核对
python import_problems_to_contest.py -c https://usts.fun/contest/1091 --check

# 2. 导入指定单道题目（如导入 USTS-13L，默认展示题号为 L）
python import_problems_to_contest.py -p L

# 3. 导入单道题目并手动指定展示题号（如将 L 题设为展示题号 M）
python import_problems_to_contest.py -p L --display-id M

# 4. 批量导入多道题目
python import_problems_to_contest.py -p K L

# 5. 全量增量导入（自动扫描团队中所有缺失题目并导入）
python import_problems_to_contest.py

# 6. 演练模式（仅打印导入计划，不实际提交网络请求）
python import_problems_to_contest.py --dry-run
```

---

### 6.3 完整命令行参数表

| 参数名 | 简写 | 默认值 | 作用与说明 |
| :--- | :---: | :---: | :--- |
| `--contest` / `--cid` | `-c` | `1091` | 目标比赛编号或比赛完整 URL（如 `1091` 或 `https://usts.fun/contest/1091`）。 |
| `--gid` | 无 | `1022` | 源团队编号（默认 `1022`）。 |
| `--problem` / `--problems` | `-p` | 无 | 指定要导入的一道或多道题目（如 `L`、`USTS-13L`）。不传则自动增量导入所有缺失题。 |
| `--display-id` | 无 | 自动提取 | 手动指定单题在比赛中的展示题号（如 `A`、`B`...，仅导入单题时生效）。 |
| `--dry-run` | 无 | `False` | 演练模式：仅打印导入计划与题号映射，不发起实际请求。 |
| `--check` | 无 | `False` | 检查模式：仅输出比赛当前题单与团队题库的对齐状态表格。 |
| `--color` | 无 | 自动检测 | 强制开启终端彩色高亮输出。 |
| `--no-color` | 无 | `False` | 禁用终端彩色输出。 |

---

## 7. 本地题目编号快捷交换工具 (swap_problem_order.py)

在比赛题单编排过程中，出题组经常需要对题目顺序进行精细化调整（例如调平难度梯度、交换签到题或防 AK 题的位置）。本仓库提供 `swap_problem_order.py` 自动化工具，支持安全、原子化地交换本地题号。

### 7.1 核心特性
1. **两两快速互换**：只需指定两个题号（如 `python swap_problem_order.py A B`），即可将对应题目的所有目录与元数据对调；
2. **多题全量重排 (`--reorder`)**：支持传入重排后的题号序列（如 `--reorder B A C D ...`），一键将整套赛题按新题序重编；
3. **全局原子同步**：
   - 自动安全重命名单题工程目录（如 `USTS-13A/` 与 `USTS-13B/`）；
   - 自动更新目录内的 `probhub.yaml`（`id: USTS-13*`）与 `meta.json`；
   - 自动重命名 `Solution/` 题解文件并更新第一行标题（`# USTS-13* ... - 官方题解`）；
   - 自动同步更新 `.automation/state.json` 与 `typst-statement/` 题单索引；
4. **安全保护与演练模式**：
   - 使用基于 UUID 的临时中转目录，避免重命名文件冲突，出现异常自动回滚；
   - 支持 `--dry-run` 预览置换方案与受影响文件清单，不改写磁盘；
5. **规范源自动核验**：交换完成后自动运行 `probhub lint` 检验受影响题目，确保 100% 符合 ProbHub 规范；
6. **可选联动 OJ 比赛 (`--sync-contest`)**：支持带参数同步对调线上比赛（如 Contest 1091）中的展示题号（Display ID）。

---

### 7.2 常用调用场景与命令示例

在项目根目录下直接运行：

```powershell
# 1. 打印查看当前本地所有题目的编号、题名与状态列表
python swap_problem_order.py --list
# 或简写
python swap_problem_order.py -l

# 2. 演练预览：查看交换题目 A 与题目 B 的置换方案（不写入磁盘）
python swap_problem_order.py A B --dry-run

# 3. 两两互换：将题目 A 与题目 B 的本地题号互换（支持单字母或完整 ID）
python swap_problem_order.py A B
# 亦可使用完整编号或题目中文名
python swap_problem_order.py USTS-13A USTS-13B
python swap_problem_order.py "秒数拆分" "三数居中"

# 4. 全量重排：按给出的新序列重新指派题号（原 B 变为 A，原 A 变为 B）
python swap_problem_order.py --reorder B A C D E F G H I J K L

# 5. 互换本地题号，同时联动同步 OJ 比赛中的题号 (Display ID)
python swap_problem_order.py A B --sync-contest
# 指定特定比赛编号联动同步
python swap_problem_order.py A B --sync-contest -c 1091
```

---

### 7.3 完整命令行参数表

| 参数名 | 简写 | 默认值 | 作用与说明 |
| :--- | :---: | :---: | :--- |
| `problems` | 无 | 无 | 待交换的两个题目编号（如 `A B` 或 `USTS-13A USTS-13B`）。 |
| `--list` | `-l` | `False` | 仅输出当前本地题库所有题目的编号与概要列表。 |
| `--reorder` | `-r` | 无 | 按新顺序重排题目序列（输入期望排在 A, B, C... 位置的当前题号列表）。 |
| `--dry-run` | `-n` | `False` | 演练模式：仅打印置换方案与受影响文件，不进行实际磁盘操作。 |
| `--no-lint` | 无 | `False` | 跳过置换后的 `probhub lint` 规范源检验。 |
| `--sync-contest` / `--sync-oj` | 无 | `False` | 联动同步 OJ 比赛中的展示题号 (Display ID)。 |
| `--contest` / `--cid` | `-c` | `1091` | 联动的 OJ 比赛编号（默认 `1091`）。 |
| `--gid` | 无 | `1022` | 源团队编号（默认 `1022`）。 |
| `--workspace` | `-w` | 项目根目录 | 题库工作区根目录路径。 |
| `--color` | 无 | 自动检测 | 强制开启终端彩色高亮输出。 |
| `--no-color` | 无 | `False` | 禁用终端彩色输出。 |

---

### 7.4 协同工作建议

1. **题号交换后的 OJ 团队同步**：
   本地题号交换后，若需要将变更同步至 OJ 团队（Group 1022）题库，只需针对受影响题目运行强制更新：
   ```powershell
   python upload_problems_to_oj.py -p A B --force
   ```
2. **比赛题号联动**：
   若题目已加入比赛，交换时加上 `--sync-contest` 参数，即可一并调整比赛界面上的 Display ID，无需手动在后台逐题修改。

---

## 8. 本地出题与测试工作流 (ProbHub SOP)

每道题目的标准出题流水线如下（以新题 `USTS-13A` 为例，每步命令返回码须为 0）：

```powershell
# 1. 创建新题目骨架（评测类型为 standard 或 custom）
probhub new USTS-13A --name "秒数拆分" --judge standard

# 2. 静态格式与规范检查（必须 0 error, 0 warning）
probhub lint USTS-13A

# 3. 样例输入输出自洽性核对（确保标程精确产出样例结果）
probhub sample-check USTS-13A --no-cache

# 4. 自动化生成隐藏测试数据并由 validator 校验
probhub gen USTS-13A --apply

# 5. 沙箱完整本地评测（确认标程全 AC，错解全按预期被击杀）
probhub judge USTS-13A --no-cache

# 6. 双标程自动化差分对拍测试（100 轮无反例）
probhub stress USTS-13A --rounds 100 --seed 12345

# 7. 平铺打包测试数据为 data.zip（严禁包含子目录）
Compress-Archive -Path USTS-13A\data\sample\*, USTS-13A\data\secret\* -DestinationPath USTS-13A\data.zip -Force

# 8. 演练并一键同步到 OJ 团队
python upload_problems_to_oj.py -p A
```

> [!NOTE]
> 出题工作流只要在 **Judge** 和 **Stress** 验证通过后，将数据平铺打包成 **`data.zip`** 即代表本题单题工作圆满完成。无需执行 `probhub package`，**不要生成 DOMjudge 比赛包**。

---

## 9. 题解教学指导理念

本项目位于 `Solution/` 目录下的题解是面向刚接触算法竞赛与编程的大一入门新生编写的，严格贯彻以下指导方针：

- **返璞归真，回归简单语法本身**：
  - 严禁炫技：不使用复杂快读快写（如 `ios::sync_with_stdio(0)`、底层 `getchar` 快读等）；
  - C++ 统一采用直观的 `cin >> ...` 与 `cout << ... << endl`，代码结构清晰换行，头文件统一为 `#include <bits/stdc++.h>`；
  - Python 统一采用自然的 `input()`、`int(input())`、`map(int, input().split())` 与 `print()`；
- **全方位保姆级精讲**：
  - 每篇题解均包含：`题意简述`、`解题思路`、`常见易错点`、`C++ 参考代码与语法精讲`、`Python 参考代码与语法精讲`；
  - 耐心解释每行语法、变量定义、边界处理和数学思维，帮助新生打下扎实的编程与算法基本功。
