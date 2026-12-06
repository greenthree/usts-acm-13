# USTS-13G 截断和 - 官方题解

## 1. 题意简述
给定 $n$ 个非负整数 $a_1, a_2, \dots, a_n$ 和一个非负整数 $S$。
对于任意一个非负整数 $x$，定义函数：
$$F(x) = \sum_{i=1}^n \min(a_i, x)$$
要求找出使得 $F(x) \ge S$ 的**最小非负整数 $x$**。如果无论 $x$ 取多大都无法满足条件，则输出 `-1`。

例如：
- 样例 1 中，数组为 $[2, 9, 4, 7, 1]$，$S = 14$。当 $x = 3$ 时，截断和为 $2 + 3 + 3 + 3 + 1 = 12 < 14$；当 $x = 4$ 时，截断和为 $2 + 4 + 4 + 4 + 1 = 15 \ge 14$。因此满足条件的最小非负整数 $x = 4$。
- 样例 2 中，数组为 $[1, 2, 3]$，$S = 10$。数组中所有元素的总和仅为 $1 + 2 + 3 = 6 < 10$，无论 $x$ 取多大，截断和都无法超过 $6$，因此输出 `-1`。
- 样例 3 中，目标 $S = 0$。当 $x = 0$ 时截断和为 $0 \ge 0$，因此最小非负整数 $x = 0$。

## 2. 解题思路
这是一道非常经典的**二分答案（Binary Search on Answer）**入门题，考查单调性判定与二分查找算法。

### 2.1 函数单调性观察
观察截断和函数 $F(x) = \sum_{i=1}^n \min(a_i, x)$：
- 当 $x = 0$ 时，对每个 $a_i \ge 0$，都有 $\min(a_i, 0) = 0$，因此 $F(0) = 0$；
- 随着 $x$ 的增大，每一项 $\min(a_i, x)$ 都在单调不降地增加；
- 当 $x \ge \max(a_i)$ 时，每一项都达到最大值 $\min(a_i, x) = a_i$，截断和达到可能的最大总和 $\sum_{i=1}^n a_i$。

因为 $F(x)$ 随着 $x$ 的增加单调递增，具有清晰的**单调性**，因此我们可以使用**二分查找**来高效寻找最小的合格 $x$。

### 2.2 边界与特判
1. **$S = 0$**：
   因为 $x$ 必须是非负整数，而 $F(0) = 0 \ge 0$ 天然成立，所以当 $S = 0$ 时，答案必为 $0$。
2. **总和不足 $\sum a_i < S$**：
   $F(x)$ 无论如何都不可能超过数组所有元素之和 $\sum a_i$。如果 $\sum a_i < S$，说明无解，直接输出 `-1`。

### 2.3 二分查找过程
排除了无解和 $S=0$ 的情况后，答案必定落在区间 $[0, 10^9]$ 内（也可以设为 $[0, \max(a_i)]$）：
1. 设定二分搜索的左边界 $left = 0$，右边界 $right = 10^9$；
2. 取中间值 $mid = left + (right - left) / 2$；
3. 计算截断和 $current\_sum = \sum_{i=1}^n \min(a_i, mid)$：
   - 若 $current\_sum \ge S$，说明当前的 $mid$ 已经能够满足要求，记录该答案，并尝试向左寻找更小的解（令 $right = mid - 1$）；
   - 若 $current\_sum < S$，说明当前的 $mid$ 太小了，截断后的总和还不够，必须向右尝试更大的数（令 $left = mid + 1$）。
4. 二分循环结束后，记录的答案即为所求。

### 2.4 复杂度分析
- **时间复杂度**：二分查找的区间长度最大为 $10^9$，二分循环次数约为 $\log_2(10^9) \approx 30$ 次。每一次检验需要遍历一次长度为 $n$ 的数组，单次检验耗时 $\mathcal{O}(n)$。因此总时间复杂度为 $\mathcal{O}(n \log(\max a_i))$。在本题中 $n = 2 \times 10^5$，总运算量大约只有 $30 \times 2 \times 10^5 = 6 \times 10^6$ 次，在时限内可以在几十毫秒内轻松通过。
- **空间复杂度**：仅需存储数组 $a$ 的元素，空间复杂度为 $\mathcal{O}(n)$。

## 3. 常见易错点
1. **32 位整型溢出（必须使用 64 位整数）**：
   数组元素 $a_i \le 10^9$，$n \le 2 \times 10^5$，数组元素总和最大可达 $2 \times 10^{14}$，而目标值 $S$ 最大可达 $10^{18}$。在 C++ 中，普通的 32 位有符号整型 `int` 最大只能表示约 $2 \times 10^9$（$2^{31}-1$）。如果累加和 `total`、`current_sum` 或目标 $S$ 使用 `int` 存储，会发生严重的整数溢出导致数值变成负数，从而出现 WA。在 C++ 中，**存储和计算累加总和以及 $S$ 的变量必须使用 `long long` 类型**。
2. **$S = 0$ 时的边界处理**：
   如果将二分下界错误地从 $1$ 开始，在 $S = 0$ 时可能会输出 $1$ 而不是最小非负整数 $0$。
3. **假贪心（误以为可直接按平均值截断）**：
   部分初学者可能会误以为答案就是 $\lceil S / n \rceil$。但由于数组中较小的数（例如 $0$ 或 $1$）无法贡献到平均值那么高，实际截断和会严重不足。必须通过严格的二分查找确定临界点。
4. **二分上界取值边界（切忌随意缩小二分上界）**：
   有同学在二分时可能会随意缩小上界（例如写成 $\max(a_i) - 2$ 或 $\max(a_i) - 1$）。需要特别注意：当目标值恰好等于数组所有元素之和（即 $S = \sum_{i=1}^n a_i$）时，只有当 $x \ge \max(a_i)$ 时截断和才能完整等于总和 $S$，此时答案必须严格取到 $\max(a_i)$。如果二分上界开小了，会导致无法搜到真实答案，直接导致 WA。因此，二分上界建议直接稳妥设定为数组最大值 $\max(a_i)$ 或题目取值上限 $10^9$。
5. **末行换行**：
   所有题目均不强求在最后一行输出后换行，评测系统对末尾有无换行均能正确判定。

## 4. 参考代码与语法精讲

### 4.1 C++ 参考代码

```cpp
#include<bits/stdc++.h>
using namespace std;

int main()
{
    int n;
    long long S;
    cin >> n >> S;

    vector<int> a(n);
    long long total = 0;
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
        total += a[i];
    }

    if (S == 0)
    {
        cout << 0 << endl;
        return 0;
    }

    if (total < S)
    {
        cout << -1 << endl;
        return 0;
    }

    long long left = 0;
    long long right = 1000000000;
    long long ans = -1;

    while (left <= right)
    {
        long long mid = left + (right - left) / 2;
        long long current_sum = 0;
        for (int i = 0; i < n; i++)
        {
            current_sum += min((long long)a[i], mid);
        }

        if (current_sum >= S)
        {
            ans = mid;
            right = mid - 1;
        }
        else
        {
            left = mid + 1;
        }
    }

    cout << ans << endl;
    return 0;
}
```

#### C++ 语法细节讲解
1. `#include<bits/stdc++.h>`：
   万能头文件，包含了竞赛和日常练习所需的大多数 C++ 标准库（如 `iostream`、`vector`、`algorithm` 等）。
2. `long long` 类型的运用：
   因为 $S$ 的上限为 $10^{18}$，而元素总和可达 $2 \times 10^{14}$，均超出了标准 32 位整数 `int` 的范围（约 $\pm 2.14 \times 10^9$）。C++ 中的 `long long` 是 64 位有符号整型，取值范围约为 $[-9 \times 10^{18}, 9 \times 10^{18}]$，能够安全容纳本题的所有累加和与极值。
3. `vector<int> a(n);`：
   定义了一个长度为 $n$ 的动态数组 `a`，可以通过下标 `a[i]`（$0 \le i < n$）直接访问每一个元素。
4. `long long mid = left + (right - left) / 2;`：
   计算二分中点的标准写法。相比 `(left + right) / 2`，这种写法能有效防止当 `left` 和 `right` 都很大时两数直接相加产生整型溢出的风险。
5. `current_sum += min((long long)a[i], mid);`：
   利用 `std::min` 取 $a[i]$ 与当前截断值 $mid$ 中的较小者并累加进 `current_sum`。注意将 $a[i]$ 显式转换为 `long long`，确保与 `mid` 类型一致。
6. `cout << ans << endl;`：
   输出最终的二分答案，并通过 `endl` 输出换行符并刷新输出流。

---

### 4.2 Python 参考代码

```python
n, S = map(int, input().split())
a = list(map(int, input().split()))

total = sum(a)

if S == 0:
    print(0)
elif total < S:
    print(-1)
else:
    left = 0
    right = 10**9
    ans = -1

    while left <= right:
        mid = (left + right) // 2
        current_sum = 0
        for x in a:
            if x < mid:
                current_sum += x
            else:
                current_sum += mid

        if current_sum >= S:
            ans = mid
            right = mid - 1
        else:
            left = mid + 1

    print(ans)
```

#### Python 语法细节讲解
1. `n, S = map(int, input().split())`：
   - `input()` 读取输入的一行字符串；
   - `split()` 默认按空格将这一行切割成若干个子字符串；
   - `map(int, ...)` 将每个子字符串转化为整数；
   - 最终通过多变量解构赋值分别赋给变量 `n` 和 `S`。
2. `a = list(map(int, input().split()))`：
   将第二行输入的 $n$ 个整数转换为整型列表存储在 `a` 中。
3. `total = sum(a)`：
   Python 内置的 `sum()` 函数可以快速计算列表内所有元素的和。由于 Python 3 的整型具有原生的高精度（任意精度）特性，不需要担心整数溢出的问题。
4. `mid = (left + right) // 2`：
   `//` 是 Python 中的整数整除运算符，会自动向下取整得到整数索引。
5. `for x in a:`：
   Python 风格的直接遍历列表元素语句。对于每个元素 $x$，若 $x < mid$ 则累加 $x$，否则截断为 $mid$ 累加，逻辑简单直接。
6. `print(ans)`：
   使用内置函数 `print` 将计算得到的答案输出。
