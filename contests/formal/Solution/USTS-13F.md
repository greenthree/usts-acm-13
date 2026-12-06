# USTS-13F 双生质数 - 官方题解

## 1. 题意简述
我们称一个正整数 $x$ 是“双生质数”，当且仅当 $x$ 可以表示为两个**不同**的质数 $u$ 和 $v$ 的乘积（即 $x = u \times v$，其中 $u, v$ 均为质数且 $u \ne v$）。

给定正整数上限 $n$ 以及 $q$ 次询问。每次询问给定两个正整数 $l$ 和 $r$（$1 \le l \le r \le n$），请你求出在闭区间 $[l, r]$ 内共有多少个“双生质数”。

数据范围：$1 \le n \le 10^5$，$1 \le q \le 10^5$。

---

## 2. 解题思路

### 2.1 为什么不能对每次询问暴力求解？
在每次询问中，如果直接对区间 $[l, r]$ 内的每一个数枚举因数来判断其是否为“双生质数”，最坏情况下单次区间长度可达到 $10^5$，单次询问就需要进行大量运算。当询问次数 $q = 10^5$ 时，总运算量将高达数十亿次，必定会导致超时（Time Limit Exceeded, TLE）。

因此，我们需要采用**离线预处理**的思想：
1. **预处理所有双生质数**：在处理询问之前，先一次性找出 $1$ 到 $n$ 范围内的所有“双生质数”；
2. **前缀和加速区间查询**：借助前缀和数组，将每次区间统计的时间从 $\mathcal{O}(n)$ 降低到 $\mathcal{O}(1)$。

### 2.2 核心步骤一：埃氏筛（Sieve of Eratosthenes）求质数
“双生质数”是由两个不同的质数相乘得到的。因此，我们首先需要知道 $1$ 到 $n$ 范围内有哪些质数。

**埃氏筛的基本思想**非常直观：
- 初始化一个布尔数组 `is_prime`，初始时将所有大于等于 $2$ 的整数都假设为质数；
- 从 $2$ 开始从小到大遍历整数 $i$：
  - 如果当前数 $i$ 是质数，那么它的所有大于 $i$ 的倍数（$2i, 3i, 4i, \dots$）必然是合数，将其标记为合数（`is_prime = false`）；
- 遍历结束后，所有依然标记为质数的数字即为质数，我们将其依次存入质数列表 `primes` 中。

埃氏筛的时间复杂度为 $\mathcal{O}(n \log \log n)$，在 $n = 10^5$ 的数据规模下，只需要约 $2.4 \times 10^5$ 次操作，在毫秒级即可完成全部质数的筛选。

### 2.3 核心步骤二：生成所有“双生质数”
得到质数列表 `primes` 后，怎样找出所有的“双生质数”呢？

我们只需要用双重循环枚举所有的质数对 $(u, v)$：
- 外层循环枚举较小的质数 $u$（要求 $u \times u \le n$）；
- 内层循环枚举严格大于 $u$ 的较大质数 $v$；
- 计算乘积 $prod = u \times v$：
  - 如果 $prod > n$，说明后续更大的质数相乘必定超出 $n$，可以直接 `break` 结束内层循环；
  - 否则，将该乘积标记为双生质数（`is_twin[prod] = 1`）。

> [!NOTE]
> **算法复杂度小常识**：在 $n = 10^5$ 范围内，满足 $u < v$ 且 $u \times v \le n$ 的双生质数总共只有 $23,313$ 个。因此，内层循环的实际执行次数仅有约 2.3 万次，几乎瞬间就能执行完毕！

### 2.4 核心步骤三：前缀和实现 $\mathcal{O}(1)$ 快速查询
对于区间统计问题，**前缀和**是最基本且强大的工具：
- 定义数组 `pref[i]` 表示在 $1$ 到 $i$ 的范围内共有多少个“双生质数”；
- 递推公式为：
  $$pref[i] = pref[i - 1] + is\_twin[i]$$
- 当我们得到前缀和数组后，对于任意一次询问 $[l, r]$，区间内双生质数的数量可以直接通过差分得到：
  $$ans = pref[r] - pref[l - 1]$$

### 2.5 复杂度分析
- **时间复杂度**：
  - 埃氏筛筛选质数：$\mathcal{O}(n \log \log n)$；
  - 枚举质数对标记双生质数：约 $2.3 \times 10^4$ 次操作；
  - 计算前缀和：$\mathcal{O}(n)$；
  - 处理 $q$ 次询问：每次 $\mathcal{O}(1)$，共 $\mathcal{O}(q)$；
  - **总时间复杂度**为 $\mathcal{O}(n \log \log n + q)$，能在 0.05 秒内迅速运行完毕，远低于时限。
- **空间复杂度**：
  - 仅需若干长度为 $n + 1$ 的一维数组（标记数组与前缀和数组），空间占用仅约 1 MB，远低于 256 MB 的内存限制。

---

## 3. 常见易错点
1. **质数可以相同吗？（严格相异性）**：
   题面明确指出 $p \ne q$（$u \ne v$）。例如 $4 = 2 \times 2$、$9 = 3 \times 3$ 虽然是两个质数的乘积，但因两个质数相同，**不属于**双生质数。如果将内层循环写成从 $u$ 开始（即允许 $u = v$），就会误把完全平方数当成双生质数而被判定为 WA。
2. **更高次幂的质因子**：
   例如 $12 = 2^2 \times 3$、$18 = 2 \times 3^2$ 含有 3 个质因子，不能表示为两个质数的乘积，不属于双生质数。必须严格按照两个质数的乘积进行标记。
3. **前缀和差分的左端点易错点**：
   在计算区间 $[l, r]$ 内的答案时，必须是 `pref[r] - pref[l - 1]`。若误写为 `pref[r] - pref[l]`，则会漏掉左端点 $l$ 本身。特别当 $l = r$ 且 $l$ 恰为双生质数时，会错误输出 0。
4. **末行换行容差**：
   所有题目均不强求在最后一行输出后换行，评测系统对输出末尾的换行具备天然容差。

---

## 4. 参考代码与语法精讲

### 4.1 C++ 参考代码

```cpp
#include<bits/stdc++.h>

using namespace std;

const int MAXN = 100000;
bool is_prime[MAXN + 1];
int is_twin[MAXN + 1];
int pref[MAXN + 1];
vector<int> primes;

int main()
{
    int n, q;
    cin >> n >> q;

    // 第一步：埃氏筛求出 1 到 n 内的全部质数
    for (int i = 2; i <= n; i++)
    {
        is_prime[i] = true;
    }

    for (int i = 2; 1LL * i * i <= n; i++)
    {
        if (is_prime[i])
        {
            for (int j = i * i; j <= n; j += i)
            {
                is_prime[j] = false;
            }
        }
    }

    for (int i = 2; i <= n; i++)
    {
        if (is_prime[i])
        {
            primes.push_back(i);
        }
    }

    // 第二步：枚举两个不同的质数，标记其乘积为双生质数
    for (size_t i = 0; i < primes.size(); i++)
    {
        long long u = primes[i];
        if (u * u > n)
        {
            break;
        }
        for (size_t j = i + 1; j < primes.size(); j++)
        {
            long long prod = u * primes[j];
            if (prod > n)
            {
                break;
            }
            is_twin[prod] = 1;
        }
    }

    // 第三步：计算前缀和
    for (int i = 1; i <= n; i++)
    {
        pref[i] = pref[i - 1] + is_twin[i];
    }

    // 第四步：O(1) 回答每一次区间询问
    for (int i = 0; i < q; i++)
    {
        int l, r;
        cin >> l >> r;
        cout << pref[r] - pref[l - 1] << endl;
    }

    return 0;
}
```

#### C++ 语法细节讲解
1. `#include<bits/stdc++.h>`：
   算法竞赛万能头文件，包含了输入输出、动态数组 `vector` 等全部标准库函数。
2. `bool is_prime[MAXN + 1];`：
   定义在 `main` 函数外部的全局数组，元素会被系统自动初始化为默认值。`bool` 类型存储布尔真假（`true` 或 `false`），用来标记一个数是否为质数。
3. `1LL * i * i`：
   在做乘法时，两个 32 位整型相乘可能会超过 `int` 的范围产生整型溢出。通过乘以 `1LL`（`long long` 类型的数字 1），可以把乘法运算提升为 64 位长整型运算，避免溢出。
4. `primes.push_back(i);`：
   `vector` 是 C++ 中的动态数组容器，`push_back` 函数用于在数组末尾追加一个新元素。这里我们将筛出来的质数顺次存入质数表。
5. `cout << pref[r] - pref[l - 1] << endl;`：
   利用前缀和的性质，闭区间 $[l, r]$ 的区间和等于前 $r$ 项和减去前 $l - 1$ 项和。

---

### 4.2 Python 参考代码

```python
n, q = map(int, input().split())

# 第一步：埃氏筛求出 1 到 n 内的全部质数
is_prime = [True] * (n + 1)
is_prime[0] = is_prime[1] = False

p = 2
while p * p <= n:
    if is_prime[p]:
        for i in range(p * p, n + 1, p):
            is_prime[i] = False
    p += 1

primes = [i for i in range(2, n + 1) if is_prime[i]]

# 第二步：枚举两个不同的质数，标记其乘积为双生质数
is_twin = [0] * (n + 1)
for i in range(len(primes)):
    u = primes[i]
    if u * u > n:
        break
    for j in range(i + 1, len(primes)):
        prod = u * primes[j]
        if prod > n:
            break
        is_twin[prod] = 1

# 第三步：计算前缀和
pref = [0] * (n + 1)
for i in range(1, n + 1):
    pref[i] = pref[i - 1] + is_twin[i]

# 第四步：O(1) 回答每一次区间询问
for _ in range(q):
    l, r = map(int, input().split())
    print(pref[r] - pref[l - 1])
```

#### Python 语法细节讲解
1. `map(int, input().split())`：
   `input().split()` 读取一行并将用空格隔开的字符串拆分为列表，`map(int, ...)` 将每个字符串逐一转换为整数。
2. `[True] * (n + 1)`：
   Python 中的列表乘法语法，快速创建长度为 $n + 1$ 且每个元素初始值均为 `True` 的布尔列表。
3. `range(p * p, n + 1, p)`：
   `range` 的三个参数分别为起始值、结束边界（不包含）和步长。这里从 $p^2$ 开始，每次增加 $p$，精简优雅地遍历了 $p$ 的所有合数倍数。
4. `[i for i in range(2, n + 1) if is_prime[i]]`：
   列表推导式（List Comprehension），用来快速筛选出所有仍标记为 `True` 的质数，生成质数列表。
5. `print(pref[r] - pref[l - 1])`：
   在处理每一组查询时直接使用前缀和差分得到答案并输出。
