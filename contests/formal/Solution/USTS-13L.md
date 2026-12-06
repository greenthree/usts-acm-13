# USTS-13L 数字重构 - 官方题解与语法精讲

---

## 1. 题意简述

给定一个包含 $n$ 个正整数的数组 $a = [a_1, a_2, \dots, a_n]$。你可以进行任意多次操作，每次操作可以选择数组中的任意一个元素并将其乘以 2。

数组的**极差**定义为当前数组中“最大值”与“最小值”的差值。请计算在经过任意多次操作后，数组能够达到的**最小极差**。

---

## 2. 解题思路

### 2.1 观察与数学分析

设原数组中的最大值为 $A = \max_{1 \le i \le n} a_i$。

1. **最大值的下界约束**：
   因为题目只允许对元素“乘以 2”（不能做除法），所以每个元素只能变大或保持不变。
   这意味着，原本就等于 $A$ 的那个元素，其数值至少为 $A$。因此，最终数组的最大值 $M$ 一定满足：
   $$M \ge A$$

2. **向上对齐阶段（追赶最大值）**：
   为了让整个数组的极差尽量小，其他较小的数字必须通过不断乘以 2 来“追赶”最大值 $A$。
   我们让每个元素 $a_i$ 不断乘以 2，直到它**首次大于等于 $A$** 为止，记此时的值为 $U_i$。
   - 如果 $a_i = A$，则无需操作，$U_i = A$；
   - 如果 $a_i < A$，由于 $U_i$ 是首次达到 $\ge A$ 的值，说明在乘以 2 之前它仍然小于 $A$，因此：
     $$A \le U_i < 2A$$
   将所有元素都调整为 $U_i$ 后，数组里的每一个数都落在了区间 $[A, 2A - 1]$ 之间！
   此时，数组的极差为：
   $$\text{极差} \le (2A - 1) - A = A - 1 < A$$

3. **向下回退阶段（大根堆动态调整）**：
   在所有元素都处于 $[A, 2A - 1]$ 的状态下，我们是否还能让极差变得更小呢？
   - 此时整个数组的最小值至少为 $A$，如果我们再将最小值乘以 2，它就会变成 $\ge 2A$，直接成为新的更大最大值，极差反而会恶化。
   - 因此，要想进一步缩小极差，**唯一的可能方向是把当前队伍里的最大值缩小**。
   - 如何缩小最大值？那就是把当前取到最大值的元素“回退一步”（即除以 2）。
   - **注意回退的底线**：只有当这个数是通过若干次乘 2 变大而来的（即当前值严格大于它原本在输入中的初值 $a_i$），它才允许回退除以 2。如果当前值已经等于最初的输入值，说明它原本就是这么大，无法再缩小了！此时既然最大值无法再降，任何其他数回退只会让最小值更小，因此搜索可以直接终止。

### 2.2 算法实现流程

1. 遍历原数组，找出初始最大值 $A$。
2. 将每个元素 $a_i$ 乘以 2 直到首次 $\ge A$。使用大根堆（优先队列 `priority_queue`）记录每个二元组 `(当前值, 初始值)`，同时用一个变量 `min_val` 记录当前数组中的最小值。
3. 初始时，极差即为“堆顶最大值 - 当前最小值 `min_val`”。
4. 不断从大根堆中弹出堆顶最大值 $(cur, orig)$：
   - 若 $cur == orig$（当前值已经触达初始输入值，无法继续缩小），跳出循环。
   - 否则，将该元素回退：$nxt = cur / 2$，用 $nxt$ 更新全局最小值 `min_val = min(min_val, nxt)`，然后将 $(nxt, orig)$ 重新压入堆中。
   - 用当前新的堆顶减去 `min_val` 更新答案。
5. 最终记录的最小极差即为最优解。

### 2.3 复杂度分析

- **时间复杂度**：每个元素最多除以 2 回退一次（因为回退一次后其值必然 $< A$，在它再次成为堆顶之前所有大于 $A$ 的元素都会被处理完并最终受限于初始等于 $A$ 的元素而终止）。每个元素最多进出堆 2 次，单次堆操作耗时 $O(\log n)$。总时间复杂度为 $O(n \log n)$，处理所有测试数据总耗时在几十毫秒以内。
- **空间复杂度**：优先队列存储 $n$ 个元素，空间复杂度为 $O(n)$。

---

## 3. 常见易错点

1. **贪心未回退（思路漏洞）**：
   很多初学者以为只要把每个数都乘 2 追赶到 $\ge A$ 就完成了。但在样例 1 中，$[3, 5, 7]$ 若直接追赶会变为 $[12, 10, 7]$（极差为 $12 - 7 = 5$），而正解是将 12 回退为 6，得到 $[6, 5, 7]$，极差仅为 $7 - 5 = 2$。
2. **整型溢出（数据类型）**：
   题目中元素 $a_i$ 可达 $10^9$。虽然 $a_i$ 本身在 32 位带符号整型范围内，但向上乘 2 后会接近 $2 \times 10^9$。为了防止中间运算溢出产生未定义行为，C++ 中建议所有数值变量统一使用 `long long`。
3. **回退越界**：
   除以 2 回退时，一定要判断当前值是否等于初始值。原数组中的元素不能被除到比初始值更小。
4. **末行换行容差**：
   比赛评测机（DOMjudge / Testlib）对输出行末的空白字符与最后一行是否包含换行符具备天然容差，所有题目均不强求在最后一行输出后换行。

---

## 4. 参考代码与语法精讲

### 4.1 C++ 参考代码

```cpp
#include<bits/stdc++.h>

using namespace std;

// 处理单组测试数据
void solve()
{
    int n;
    cin >> n;
    vector<long long> a(n);
    long long max_orig = 0;
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
        if (a[i] > max_orig)
        {
            max_orig = a[i];
        }
    }

    // 大根堆：默认按 pair 的 first（当前数值）从大到小排序
    // pair.first 存储当前翻倍后的值，pair.second 存储原本的初始值
    priority_queue<pair<long long, long long>> pq;
    long long min_val = 4e18; // 设置一个极大的初始最小值

    // 第一步：让所有数字追赶到 >= max_orig
    for (int i = 0; i < n; i++)
    {
        long long cur = a[i];
        while (cur < max_orig)
        {
            cur = cur * 2;
        }
        pq.push({cur, a[i]});
        if (cur < min_val)
        {
            min_val = cur;
        }
    }

    // 初始极差
    long long ans = pq.top().first - min_val;

    // 第二步：尝试回退堆顶的最大值
    while (!pq.empty())
    {
        pair<long long, long long> top_elem = pq.top();
        long long cur = top_elem.first;
        long long orig = top_elem.second;
        pq.pop();

        // 如果当前最大值已经等于它的初始值，说明再也不能变小了，退出
        if (cur == orig)
        {
            break;
        }

        // 将当前最大值除以 2 回退
        long long nxt = cur / 2;
        if (nxt < min_val)
        {
            min_val = nxt;
        }
        pq.push({nxt, orig});

        // 重新计算并更新最小极差
        long long cur_diff = pq.top().first - min_val;
        if (cur_diff < ans)
        {
            ans = cur_diff;
        }
    }

    cout << ans << endl;
}

int main()
{
    int t;
    cin >> t;
    while (t--)
    {
        solve();
    }
    return 0;
}
```

#### C++ 语法细节讲解

1. **`priority_queue<pair<long long, long long>> pq;`**：
   - `priority_queue` 是 C++ 标准库中的优先队列容器，底层是一个堆结构。
   - 默认情况下它是一个**大根堆**，每次调用 `pq.top()` 可以用 $O(1)$ 时间获取当前堆中的最大值。
   - 当元素是 `pair` 时，优先队列默认先按 `first` 比较大小；如果 `first` 相同，再按 `second` 比较大小。我们利用这个性质将当前数值存入 `first`，原始初值存入 `second`。
2. **`long long` 类型的运用**：
   - 常见的基础数据类型 `int` 的范围通常是 $-2 \times 10^9 \sim 2 \times 10^9$。在本题中，当输入接近 $10^9$ 时，乘以 2 接近 $2 \times 10^9$。
   - 使用 `long long` 可以表示到 $\pm 9 \times 10^{18}$，完全不用担心整数溢出为负数的常见错误。
3. **`while (t--)` 多组数据循环**：
   - 竞赛中常见的多组数据读取模板。输入测试组数 $t$ 后，循环执行 $t$ 次，每次调用独立封装的 `solve()` 函数，结构清晰，变量作用域干净隔离。

---

### 4.2 Python 参考代码

```python
import heapq

def solve():
    n = int(input())
    a = list(map(int, input().split()))
    max_orig = max(a)
    
    pq = []
    min_val = float('inf')
    
    # 第一步：所有数字乘 2 追赶到 >= max_orig
    for x in a:
        cur = x
        while cur < max_orig:
            cur *= 2
        # Python 的 heapq 默认是小根堆，存入负数 (-cur) 即可实现大根堆
        heapq.heappush(pq, (-cur, x))
        if cur < min_val:
            min_val = cur
            
    # 当前初始极差：-pq[0][0] 即为最大值
    ans = -pq[0][0] - min_val
    
    # 第二步：尝试回退堆顶的最大值
    while len(pq) > 0:
        neg_cur, orig = heapq.heappop(pq)
        cur = -neg_cur
        
        # 如果当前最大值已经等于初始值，无法再缩小，退出循环
        if cur == orig:
            break
            
        nxt = cur // 2
        if nxt < min_val:
            min_val = nxt
            
        heapq.heappush(pq, (-nxt, orig))
        
        cur_diff = -pq[0][0] - min_val
        if cur_diff < ans:
            ans = cur_diff
            
    print(ans)

t = int(input())
for _ in range(t):
    solve()
```

#### Python 语法细节讲解

1. **`import heapq` 与小根堆模拟大根堆**：
   - Python 自带的 `heapq` 模块只提供小根堆操作（最小值在堆顶）。
   - 如果我们希望取最大值，最经典、通用的竞赛技巧就是将数值**取负数存入**：数值越大，取相反数后就越小，自然就会被排在堆顶！取出时再加一个负号恢复原数值即可。
2. **`list(map(int, input().split()))` 输入解析**：
   - `input().split()` 将一行以空格分隔的字符串切分成由单个数字字符串组成的列表。
   - `map(int, ...)` 将列表中的每个字符串转换成整数类型。
   - 外层包裹 `list(...)` 将其转换为可按索引访问的列表。
3. **整数除法运算符 `//`**：
   - 在 Python 中，单斜杠 `/` 进行的是浮点数除法（例如 `6 / 2` 得到的是浮点数 `3.0`）。
   - 双斜杠 `//` 进行的是下取整除法（例如 `6 // 2` 得到整数 `3`），确保回退后的数值始终是纯整型。
