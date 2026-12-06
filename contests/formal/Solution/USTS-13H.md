# USTS-13H 最小数位和 - 官方题解

## 1. 题意简述
对于任意非负整数 $x$，定义 $f(x)$ 为 $x$ 在十进制表示下的所有数位之和。例如：$f(1203) = 1 + 2 + 0 + 3 = 6$。

现在给定一个正整数 $n$（$1 \le n < 10^9$）。
要求在所有满足 $n \le m < 10^9$ 的整数 $m$ 中，找到一个使得数位和 $f(m)$ 最小的数 $m$。
若存在多个 $m$ 的数位和都最小，则输出其中数值最小的 $m$。

## 2. 解题思路

### 2.1 仔细审题与核心限制
首先注意题目的范围约束：
$$n \le m < 10^9$$
这意味着 $m$ 必须是正整数，且至多为 $9$ 位数（最大为 $999999999$）。

- **若存在 $10^k \ge n$ 且 $10^k \le 10^8$**：
  我们知道形如 $10^k$（$10, 100, 1000, \dots$）的数，其最高位为 $1$，其余位全为 $0$，数位和为 $f(10^k) = 1$。
  由于正整数的数位之和最小只能是 $1$，因此若区间 $[n, 10^9 - 1]$ 内存在形如 $10^k$ 的数，答案必定是满足 $10^k \ge n$ 的最小的那个 $10^k$。
- **若 $n > 10^8$**：
  区间内不再包含任何 $10^k$（因为下一个 $10^k = 10^9$，超出上界）。此时所有的候选数都是 9 位数，其数位和必然大于等于 $2$。很多同学容易在此处陷入思维盲区，误以为依然可以输出 $10^9$ 或只能输出 $n$ 本身。

---

### 2.2 候选数枚举定理（为什么候选解至多只有 10 个？）
为了统一处理任意 $1 \le n < 10^9$ 的情况，我们可以将 $n$ 统一视作一个 $9$ 位的数字字符串（不足 $9$ 位在高位补前导字符 `'0'`）。
例如：
- 当 $n = 109$ 时，写为 9 位数即为 `000000109`；
- 当 $n = 589234120$ 时，本身就是 9 位数。

任何一个合法解 $m \in [n, 10^9 - 1]$ 同样可以表示为一个 9 位数。比较 $m$ 与 $n$：
1. **情况 1**：$m = n$。这是最基本的候选。
2. **情况 2**：$m > n$。此时从最高位向低位比较，$m$ 与 $n$ 必然存在某个最长公共前缀。设在第 $i$ 位上（从左往右），$m$ 的数字 $d$ 首次严格大于 $n$ 的对应数字 $c$（即 $d \ge c + 1$）。
   - 由于在第 $i$ 位上已经满足 $d > c$，不论后面更低位的数字填什么，$m$ 都必然大于 $n$；
   - 题目要求的上界是 $10^9 - 1 = 999999999$（各位全为 9），因此后序更低位数没有上限约束；
   - 为了让 $f(m)$ 尽量小，并且在数位和相同时让数值 $m$ 本身尽量小，**第 $i$ 位之后的所有更低数位全部填 $0$ 是绝对最优的**；
   - 同样地，第 $i$ 位的数字 $d$ 取最小的合法值 $c + 1$ 也是绝对最优的（取更大的数字只会让数位和变大、数值本身变大）。

由此可得重要结论：
**全局最优的答案，必定在以下至多 10 个候选数中产生：**
- 候选 0：$n$ 本身；
- 候选 $1 \sim 9$：将 9 位表示中的第 $i$ 位（$0 \le i < 9$ 且该位字符 $< \text{'9'}$）加 1，并将该位之后的所有低位全部置为 `'0'` 所得到的新数。

我们只需要将这至多 10 个候选数生成出来，分别计算它们的数位和，挑出“数位和最小，若相同则数值最小”的数即可！

### 2.3 复杂度分析
- **时间复杂度**：候选数总共不超过 $10$ 个。计算一个至多 9 位数的数位和仅需做几次整除与取模，单次计算时间复杂度为 $\mathcal{O}(1)$。整体时间复杂度为 $\mathcal{O}(1)$，耗时在 1 毫秒以内。
- **空间复杂度**：仅需保存这几个候选数字，空间复杂度为 $\mathcal{O}(1)$。

---

## 3. 常见易错点
1. **贪心认为答案永远是 $10^k$**：
   有同学直接输出大于等于 $n$ 的最小 $10^k$。当输入 $n > 10^8$ 时（例如 $n = 200000000$），程序会计算出 $10^9$ 并输出，违反了题目中 $m < 10^9$ 的明确约束，导致解答错误（WA）。
2. **暴力循环导致超时（TLE）**：
   有同学写了一个从 $n$ 开始依次令 $m \gets m+1$ 并计算数位和的循环。当 $n = 100000001$ 时，下一个数位和为 $2$ 的数是 $100000010$，虽然步长很小，但如果在极端测试用例下区间极大，逐一枚举将遍历数亿次操作，导致程序运行超时。
3. **末行换行**：
   所有题目均不强求在最后一行输出后换行，评测系统对输出末尾的换行具备天然容差。

---

## 4. 参考代码与语法精讲

### 4.1 C++ 参考代码

```cpp
#include<bits/stdc++.h>

using namespace std;

// 计算非负整数 x 的数位之和
long long get_digit_sum(long long x)
{
    long long s = 0;
    while (x > 0)
    {
        s += x % 10;
        x /= 10;
    }
    return s;
}

int main()
{
    long long n;
    cin >> n;

    // 将 n 转换为 9 位的字符串（不足 9 位在左侧补 '0'）
    string s = to_string(n);
    while (s.size() < 9)
    {
        s = "0" + s;
    }

    // 收集所有潜在的最优候选数
    vector<long long> candidates;
    candidates.push_back(n);

    for (int i = 0; i < 9; i++)
    {
        if (s[i] < '9')
        {
            string t = s;
            t[i]++;
            for (int j = i + 1; j < 9; j++)
            {
                t[j] = '0';
            }
            candidates.push_back(stoll(t));
        }
    }

    // 从候选数中寻找数位和最小（相同取数值最小）的答案
    long long best_ans = candidates[0];
    long long min_sum = get_digit_sum(candidates[0]);

    for (int i = 1; i < (int)candidates.size(); i++)
    {
        long long current_val = candidates[i];
        long long current_sum = get_digit_sum(current_val);

        if (current_sum < min_sum)
        {
            min_sum = current_sum;
            best_ans = current_val;
        }
        else if (current_sum == min_sum && current_val < best_ans)
        {
            best_ans = current_val;
        }
    }

    cout << best_ans << endl;

    return 0;
}
```

#### C++ 语法细节讲解
1. `#include<bits/stdc++.h>`：
   万能头文件，包含了 `iostream`（输入输出流）、`string`（字符串）、`vector`（动态数组）等基础标准库。
2. `get_digit_sum(long long x)`：
   经典的提取数位算法。每次通过 `x % 10` 取出最低位数字累加到 `s`，再通过 `x /= 10` 丢掉最低位，循环直到 `x` 为 0 为止。
3. `to_string(n)` 与补前导零：
   - `to_string(n)` 将数值类型的整数转换为标准字符串；
   - `while (s.size() < 9) s = "0" + s;` 可以在字符串左侧不断拼接字符 `'0'`，使得不论 $n$ 有多大，均规范对齐为 9 位数字。
4. `t[i]++` 与 `stoll(t)`：
   - 字符在内存中以 ASCII 编码存储，`t[i]++` 即将当前数字字符变成其下一个字符（例如 `'2'` 变成 `'3'`）；
   - `stoll`（string to long long）将处理完毕的 9 位数字字符串重新转换为 `long long` 类型的数值。
5. 候选比较逻辑：
   - 遍历 `candidates` 数组，优先比较 `current_sum < min_sum`；
   - 若数位和相同，再根据题意要求选择较小的数值 `current_val < best_ans`。

---

### 4.2 Python 参考代码

```python
def get_digit_sum(x):
    s = 0
    for ch in str(x):
        s += int(ch)
    return s

n = int(input())

# 将数字转换为长度为 9 的字符串，不足 9 位在左侧补 0
s = str(n).zfill(9)

candidates = [n]

for i in range(9):
    if s[i] < '9':
        # 将第 i 位数字加 1，并将后面所有位替换为 '0'
        new_digit = chr(ord(s[i]) + 1)
        cand_str = s[:i] + new_digit + '0' * (8 - i)
        candidates.append(int(cand_str))

# 从候选数中寻找数位和最小（相同取数值最小）的答案
best_ans = candidates[0]
min_sum = get_digit_sum(best_ans)

for cand in candidates[1:]:
    cur_sum = get_digit_sum(cand)
    if cur_sum < min_sum:
        min_sum = cur_sum
        best_ans = cand
    elif cur_sum == min_sum and cand < best_ans:
        best_ans = cand

print(best_ans)
```

#### Python 语法细节讲解
1. `str(n).zfill(9)`：
   Python 字符串自带的 `zfill(width)` 方法非常便捷，如果字符串长度小于指定的宽度 `width`，会在左边自动补充字符 `'0'` 直到满足长度。
2. `chr(ord(s[i]) + 1)`：
   - `ord(ch)` 获取字符的 ASCII 码值；
   - `+ 1` 后再用 `chr(...)` 转回对应的字符，便实现了将 `'3'` 变成 `'4'`。
3. `s[:i] + new_digit + '0' * (8 - i)`：
   利用 Python 优雅的字符串切片与乘法拼接语法：
   - `s[:i]` 获取前 $i$ 个不变的前缀；
   - `new_digit` 为加 1 后的第 $i$ 位；
   - `'0' * (8 - i)` 快速生成指定数量的 `'0'` 填充后缀。
4. 双重最值比较：
   代码中采用最直观的 `for` 循环遍历与比较，完全不需要使用复杂的 Lambda 表达式或高级函数，非常适合零基础新生阅读理解。
