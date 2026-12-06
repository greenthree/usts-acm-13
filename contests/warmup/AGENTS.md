# 校赛热身赛 - Agent 协作与出题规范手册 (AGENTS.md)

本文件是 **校赛热身赛** 题库工作区的规范指南与操作守则。所有进入本代码库的 AI Agent 与出题协作者必须严格遵守本文件制定的各项纪律。

---

## 1. 项目概述与出题理念

- **项目定位**：打造高质量、可直接用于算法竞赛（ICPC / CCPC / DOMjudge）的高标准校赛热身赛题库。
- **构建核心**：采用 **ProbHub (Workspace Schema v1)** 确定性出题构建系统进行全生命周期管理。单题完成标志为沙箱评测（Judge）、对拍（Stress）与测试数据归档（`data.zip`），**无需生成 DOMjudge 比赛包**。
- **出题理念**：
  - 严谨科学：严禁出“卡常数”、“无逻辑特判”或“题意含糊不清”的题目。
  - 数据充分：杜绝弱数据，落实三层错解枚举（思路层、复杂度层、实现层）与定向击杀。
  - 独立双验：每道题目必须配备至少两套独立实现的标程（`std.cpp` 与 `std2.cpp`），并进行自动化对拍差分验证。
  - 格式友好与末行容差：评测系统采用通用竞赛标准（Testlib / Standard Judge），对输出末尾的空白字符与末行换行符具备天然容差，**所有题目都不强求在最后一行输出后换行**，末行有无换行均视为等价正确，严禁刻意卡选手末行换行。
  - 返璞归真与教学导向：面向大学入门新生的训练与题解，**不应该展示太多花里胡哨的东西（如快读快写、复杂黑科技语法等），应该回归简单语法本身**。循序渐进，引导新生扎实掌握语言基础与算法思维。

---

## 2. 命名与编号规范

1. **题目 ID 命名规则**：
   - 统一格式为：`USTS-13RE*`，其中 `*` 为大写英文字母。
   - 序号自 **`USTS-13REA`** 开篇，后续按 `USTS-13REB`、`USTS-13REC`、…… 顺序递增。
   - 题目在文件系统中的目录名必须与 ID 严格一致（如 `./USTS-13REA/`）。
2. **赛事顺序**：
   - 赛事正式题序由 `.probhub/workspace.yaml` 中的 `problems` 数组顺序决定，不要依赖外部动态英文字母。

---

## 3. 规范源与生成物边界（唯一事实来源原则）

### 3.1 允许且必须维护的规范源 (Source of Truth)
| 规范源文件 | 职责与内容 |
| :--- | :--- |
| `.probhub/workspace.yaml` | 赛事标题、题序列表、全局 Typst 排版配置、禁止占位符 |
| `<ID>/probhub.yaml` | 题目元数据、时空限制、评测类型、代码期望矩阵、数据组与 recipes |
| `<ID>/problem.md` | 题面 Markdown 源文本 |
| `<ID>/code/` | 题目源代码（`validator.cpp`、`std.cpp`、`std2.cpp`、`inmaker.cpp`、错解等） |
| `<ID>/data/sample/` | 样例输入与输出（`1.in`、`1.ans`） |
| `<ID>/data/secret/` | 隐藏测试数据（优先通过 `data.recipes` 结合生成器全自动产生） |

### 3.2 交付物与非必需生成物说明
1. **单题终态交付物**：
   - **`<ID>/data.zip`**：在 Judge 与 Stress 验证全部通过后，将全部 sample 与 secret 数据直接平铺打包生成的 zip 文件。
2. **明确不要生成的冗余产物（无需生成）**：
   - **不要生成 DOMjudge 比赛包**（即不要执行 `probhub build`、`probhub package`，无需生成根目录 `<ID>.zip`）。
3. **严禁手工编辑的中间生成物 (Generated Artifacts)**：
   - `meta.json`、`problems.json`、`problem.yaml`、`domjudge-problem.ini`
   - `.probhub/build.lock`、`.probhub/checkpoints/`、`.probhub/generations/`
   - `.probhub/gen-manifest.json`、`judge-evidence-v2.json`
   若发现上述中间文件异常，修改规范源并重跑命令即可，严禁手动篡改。

---

## 4. 题面编写守则 (`problem.md`)

题面使用标准 Markdown 编写，标题层级与章节排版结构必须严格统一规范：

1. **题面 Markdown 核心结构规范**：
   - 题面文件必须**恰好只有一个 H1 标题**（`# <题名>`），且题名必须与 `probhub.yaml` 中的 `name` 一致。
   - 题面正文标准结构应为：
     ```markdown
     # <题名>

     ## 题面描述
     <题目背景、问题陈述与核心要求>

     ## 输入描述
     <输入格式、各变量类型与数据范围约束>

     ## 输出描述
     <输出格式规范与精度要求>

     ### 提示
     #### 样例解释 #1：
     <样例 1 的解释>

     #### 样例解释 #2：
     <样例 2 的解释>
     ```

2. **各章节编写守则与约束**：
   - **`## 题面描述`**：清晰、准确阐述题目背景与逻辑。
   - **`## 输入描述`**：明确输入的每行变量含义、类型及取值范围。对于无输入题目，写为：`本题无输入。`
   - **`## 输出描述`**：明确输出格式要求。

   - **`## 提示`**：用于补充说明、数据边界、背景提示或样例解释。
   - **`#### 样例解释 #n：`**：题面样例解释的格式必须统一采用四级标题：`#### 样例解释 #n：`（其中 $n$ 为对应样例编号，例如 `#### 样例解释 #1：`、`#### 样例解释 #2：`），清晰解释对应样例的演算过程或边界意义。

3. **数学公式与符号**：
   - 数学变量、范围约束统一使用 LaTeX 行内公式，如：`$n$`、`$1 \le n \le 10^5$`。
   - 乘号必须使用 `\times`（如 `$2 \times 10^5$`），不得使用字母 `x` 或 `*`。

4. **引言/题头金句 (Quote)**：
   - 不要生成引言
5. **yaml中的题目难度**：**probhub.yaml 中的题目难度一定要写为 0**
6. **无输入题目的表述**：
   - 输入格式写为：`本题无输入。`
   - 样例输入文件为空文件（0 字节）。

7. **输出末行换行纪律**：
   - **不强求末行换行**：题面与评测规范中，**所有题目都不强求在最后一行输出后换行**（末行包含 `\n` 或不包含 `\n` 均可正常通过）。在编写题解或设定期望时，不得将“末尾缺少换行”列为格式错误或判定为 WA/PE，编写题面与题解时不要描述，默认即可。

---

## 5. 代码矩阵与评测规范 (`code/`)

每道题目必须在 `code/` 目录下提供以下程序：

1. **输入校验器 `code/validator.cpp`**：
   - 必须使用 `testlib.h`。
   - 严密校验每一个输入的取值范围、格式（空格、换行符）、变量间逻辑关系及 EOF：
     ```cpp
     #include "testlib.h"
     int main(int argc, char* argv[]) {
         registerValidation(argc, argv);
         // 检验逻辑...
         inf.readEof();
         return 0;
     }
     ```
2. **主标程 `code/std.cpp`**：
   - 算法竞赛标准正解，时间与空间复杂度达到最优，必须在全量测试点（sample + secret）均获得 `AC`。
3. **独立实现的第二标程 `code/std2.cpp`**：
   - 与 `std.cpp` 具有独立的实现或算法差异（例如不同数据结构、不同 I/O 实现、不同递推方式等）。
   - 必须在 `<ID>/probhub.yaml` 中配置 `independence` 声明：
     ```yaml
     - file: code/std2.cpp
       expected:
         status: AC
         all: true
       independence:
         from: code/std.cpp
         basis: key_implementation  # 或 algorithm
         note: 独立第二标程的差异说明。
     ```
4. **错解矩阵 `code/wrong*.cpp`**：
   - 必须至少枚举并实现针对该题的典型错解：
     - 思路层错解（如贪心假算法、状态不完整的 DP、自认身份的 LLM 直出回答等）。
     - 实现层错解（如整型溢出、未清空数组、浮点精度误差等）。
   - 在 `probhub.yaml` 中声明 `expected: {status: WA}` 并通过 `data.groups` 指认定向击杀。
5. **测试数据生成器 `code/inmaker.cpp`**：
   - 必须基于 `testlib.h`，并在 `main` 开头调用 `registerGen(argc, argv, 1)`。
   - 输出统一流向 `stdout`，严禁向文件直接输出。

---

## 6. 数据强度纪律 (`data/`)

根据「校赛热身赛」测试数据纪律与标准：
1. **测试点数量规范**：
   - 每道题目的测试点数量控制在 **15 ~ 30 个**（如 `rand01` ~ `rand20` 或 `empty01` ~ `empty20`）。
   - 兼顾评测机减负的轻量与评测严密性，建议设为 15 ~ 25 个以确保对边界情形与各层错解的充分击杀。
2. **配方生成驱动 (`data.recipes`)**：
   - 所有 secret 测试数据必须在 `probhub.yaml` 的 `data.recipes` 中显式登记。
   - 严禁出现无 recipe 的孤儿测试点。
   - 手工构造的极值/边界数据声明 `manual: true`；其余由 `generator: code/inmaker.cpp` 带参生成。
3. **换行一致性与末行容差**：
   - 所有 `.in` 和 `.ans` 统一使用 **LF (`\n`)**，确保跨平台哈希一致。
   - **末行换行不作强求**：标准评测端对选手输出在最后一行的末尾是否包含换行符（`\n`）具备天然容差，**所有题目都不强求在最后一行输出后换行**。严禁在错解击杀、数据校验或测试点设计中将“末行未换行”作为判错理由。
4. **测试数据归档与打包 (`data.zip`)**：
   - **打包时机**：在完成 Judge（沙箱评测）和 Stress（对拍测试）全部通过之后执行。
   - **平铺存储规则（严禁包含子目录）**：将题目所有的 sample（样例）和 secret（隐藏测试数据）全部直接平铺打包存放在题目根目录的 `data.zip` 文件中（即 `<ID>/data.zip`），压缩包内根目录直接为 `.in` 与 `.ans` 文件，严禁出现 `sample/` 或 `secret/` 等子文件夹。
   - **完成判定**：成功生成 `<ID>/data.zip` 即代表单题全部工作已圆满完成。

---

## 7. 出题与交付标准流水线 (SOP)

当 Agent 被分配创建或修改题目（如新出 `USTS-13REA`）时，**必须严格按以下顺序执行命令**，每一步必须退出码为 0：

### 第一步：创建题目骨架
```powershell
probhub new USTS-13REA --name "题目中文名" --judge standard
```

### 第二步：编写规范源
- 编辑 `USTS-13REA/problem.md`（题面描述、格式、包含样例展示的说明/提示）。
- 编辑 `USTS-13REA/code/` 下的 `validator.cpp`、`std.cpp`、`std2.cpp`、`inmaker.cpp`、`wrong.cpp` 等。
- 编辑 `USTS-13REA/probhub.yaml`（配置 10~20 组 recipes、数据组击杀矩阵、时空限制与 stress 配置）。

### 第三步：静态格式检查 (Lint)
```powershell
probhub lint USTS-13REA
```
*检查结果必须为 `errors: 0, warnings: 0`。*

### 第四步：样例自洽性核对 (Sample Check)
```powershell
probhub sample-check USTS-13REA --no-cache
```
*确认标程精确复现样例输出（`sample_answers_match`）。*

### 第五步：自动化生成与验证数据 (Data Gen)
```powershell
probhub gen USTS-13REA --apply
```
*根据 recipes 编译生成器、通过 validator 检验并由标程产出 `.ans`。*

### 第六步：沙箱完整评测 (Judge)
```powershell
probhub judge USTS-13REA --no-cache
```
*确认退出码为 0，并且最终事件为 `all_expectations_met`（标程全 AC，错解全按预期状态被击杀）。*

### 第七步：差分对拍测试 (Stress Test)
```powershell
probhub stress USTS-13REA --rounds 100 --seed 12345
```
*双标程进行 100 轮差分对拍，结果必须为 `passed` 且 `counterexample: null`。*

### 第八步：平铺打包数据并完成交付 (Package Data)
```powershell
Compress-Archive -Path USTS-13REA\data\sample\*, USTS-13REA\data\secret\* -DestinationPath USTS-13REA\data.zip -Force
```
*将 sample 和 secret 目录下全部测试点（`.in` 与 `.ans`）直接平铺压缩至题目根目录下的 `data.zip`（严禁建立子文件夹）。*

### 第九步：登记发布索引与官方题解 (Index & Solution)
- **题解撰写**：在 `Solution/<ID>.md`（如 `Solution/USTS-13REA.md`）撰写符合入门教学指导思想的官方题解。

---

> [!IMPORTANT]
> **出题完成界限与禁止多余操作（核心纪律）**：
> 1. **出题完成标志**：只要在 **judge** 和 **stress** 验证通过后，将数据平铺打包成 **`data.zip`**，即算圆满完成一题的工作！
> 2. **不要生成 DOMjudge 比赛包**：严禁执行 `probhub package`、`probhub build`，不要生成根目录 `<ID>.zip`。
> 3. **无需多余流程**：无需执行 `probhub checkpoint`、`probhub seal`、`probhub verify-package` 或 `probhub status`。

---
## 8. 参考模板题

在维护或新增题目时，可直接参考正赛已完成的标杆题：
- **参考路径**：[`../formal/USTS-13A/`](../formal/USTS-13A/)

---

## 9. 题解编写规范与教学指导思想 (`Solution/`)

题库在 `Solution/` 目录下按 `USTS-13RE*.md` 维护每道题的官方题解。面向大一入门新生，题解与参考代码必须严格落实以下指导思想：

1. **核心指导思想：返璞归真，回归简单语法本身**：
   - **对于入门的新生不应该展示太多花里胡哨的东西，如快读，应该回到简单语法本身**。
   - **严禁炫技**：严禁在新生题解中引入与核心算法无关的优化黑科技，包括但不限于：
     - C++ 快读快写（`ios::sync_with_stdio(false)`、`cin.tie(nullptr)`、手写 `getchar` 快读等）；
     - Python 快读快写（`sys.stdin.read().split()`、`sys.stdout.write()`、字节码 `LOAD_FAST` 优化等）；
     - 复杂的 Lambda 尾置返回、复杂位运算压缩等。
   - **回归标准朴素写法**：
     - C++ 统一使用最直观的 `cin >> ...;` 和 `cout << ... << endl;`，禁止使用 `if (!(cin >> s >> k)) return 0;` 的写法，直接使用 `cin >> ...;`；
     - C++ 码风要求：头文件必须用 `#include<bits/stdc++.h>`, 大括号 `{` 必须换行，不得压行；
     - Python 统一使用最自然的 `input()`、`int(input())`、`map(int, input().split())` 和 `print()`。

2. **题解结构与通俗语法精讲**：
   - 每篇题解必须包含：
     1. `## 1. 题意简述`（简明数学与逻辑抽象）
     2. `## 2. 解题思路`（思维过程、复杂度分析）
     3. `## 3. 常见易错点`（新手常踩的坑，如整除截断、整型溢出等，并注明“所有题目均不强求在最后一行输出后换行”）
     4. `## 4. 参考代码与语法精讲`：
        - `### 4.1 C++ 参考代码` + `#### C++ 语法细节讲解`
        - `### 4.2 Python 参考代码` + `#### Python 语法细节讲解`
   - 语法讲解要通俗友好，耐心解释每一行关键代码的作用（如头文件、输入函数、变量类型含义），帮助零基础新生建立坚实纯粹的编程基础。
