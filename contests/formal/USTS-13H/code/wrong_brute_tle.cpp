#include <bits/stdc++.h>
using namespace std;

// 复杂度错解：从 n 开始逐个递增检查 m 的数位和，O(10^9) TLE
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
        long long best_m = n;
        long long min_sum = get_digit_sum(n);
        for (long long m = n; m < 1000000000LL; m++) {
            long long cur = get_digit_sum(m);
            if (cur < min_sum) {
                min_sum = cur;
                best_m = m;
                if (min_sum == 1) break;
            }
        }
        cout << best_m << "\n";
    }
    return 0;
}
