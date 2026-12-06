#include <bits/stdc++.h>
using namespace std;

// 边界与思路错解：二分上界设为 1e9 且未特判无解，无解时错误输出 1000000000
int main() {
    int n;
    long long S;
    if (cin >> n >> S) {
        vector<long long> a(n);
        for (int i = 0; i < n; i++) cin >> a[i];
        long long l = 0, r = 1000000000;
        long long ans = 1000000000;
        while (l <= r) {
            long long mid = l + (r - l) / 2;
            long long sum = 0;
            for (int i = 0; i < n; i++) sum += min(a[i], mid);
            if (sum >= S) {
                ans = mid;
                r = mid - 1;
            } else {
                l = mid + 1;
            }
        }
        cout << ans << "\n";
    }
    return 0;
}
