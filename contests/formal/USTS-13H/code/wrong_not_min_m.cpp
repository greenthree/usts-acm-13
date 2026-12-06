#include <bits/stdc++.h>
using namespace std;

// 实现层错解：数位和相同时写成 <= 导致被更大的候选值覆盖
long long get_digit_sum(long long x) {
    long long s = 0;
    while (x > 0) {
        s += x % 10;
        x /= 10;
    }
    return s;
}

int main() {
    long long n;
    if (cin >> n) {
        string s = to_string(n);
        while (s.size() < 9) s = "0" + s;
        vector<long long> candidates;
        candidates.push_back(n);
        for (int i = 0; i < 9; i++) {
            if (s[i] < '9') {
                string t = s;
                t[i]++;
                for (int j = i + 1; j < 9; j++) t[j] = '0';
                candidates.push_back(stoll(t));
            }
        }
        long long best_ans = candidates[0];
        long long min_sum = get_digit_sum(candidates[0]);
        for (size_t i = 1; i < candidates.size(); i++) {
            long long current_val = candidates[i];
            long long current_sum = get_digit_sum(current_val);
            if (current_sum <= min_sum) { // 错误：应为 < 或严格在相等时取 min_val
                min_sum = current_sum;
                best_ans = current_val;
            }
        }
        cout << best_ans << "\n";
    }
    return 0;
}
