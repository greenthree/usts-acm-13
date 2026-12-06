#include <bits/stdc++.h>
using namespace std;

// 思路层错解：用位置偏移量之和的一半代替相邻交换逆序对数
int main() {
    int n;
    if (cin >> n) {
        vector<int> a(n + 1);
        for (int i = 1; i <= n; i++) cin >> a[i];
        vector<int> b(n + 1);
        for (int i = 1; i <= n; i++) cin >> b[i];
        long long sum = 0;
        for (int i = 1; i <= n; i++) {
            sum += abs(a[i] - i);
        }
        cout << sum / 2 << "\n";
    }
    return 0;
}
