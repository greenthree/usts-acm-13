#include <bits/stdc++.h>
using namespace std;

// 边界层错解：将二分下界初始化为 l = 1，导致 S = 0 时错误输出 1
int main() {
    int n;
    long long S;
    if (cin >> n >> S) {
        vector<long long> a(n);
        long long total = 0, mx = 0;
        for (int i = 0; i < n; i++) {
            cin >> a[i];
            total += a[i];
            mx = max(mx, a[i]);
        }
        if (total < S) {
            cout << -1 << "\n";
            return 0;
        }
        long long l = 1, r = mx; // 错误：下界应为 0
        long long ans = -1;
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
