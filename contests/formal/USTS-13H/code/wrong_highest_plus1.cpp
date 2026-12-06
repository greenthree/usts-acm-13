#include <bits/stdc++.h>
using namespace std;

// 思路层错解：当 n > 10^8 时只尝试将最高位加 1、其余位清零
int main() {
    long long n;
    if (cin >> n) {
        if (n <= 100000000LL) {
            long long p = 1;
            while (p < n) p *= 10;
            cout << p << "\n";
        } else {
            string s = to_string(n);
            if (s[0] < '9') {
                s[0]++;
                for (size_t i = 1; i < s.size(); i++) s[i] = '0';
                cout << s << "\n";
            } else {
                cout << n << "\n";
            }
        }
    }
    return 0;
}
