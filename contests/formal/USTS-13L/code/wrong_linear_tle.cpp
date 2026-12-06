#include <iostream>
#include <vector>
#include <algorithm>

using namespace std;

// 错误思路：不用优先队列或有序集合，每次 O(n) 全局线性扫描寻找最小值翻倍，在 n=10^5 时必然 TLE
void solve() {
    int n;
    cin >> n;
    vector<long long> a(n);
    long long mx = 0;
    for (int i = 0; i < n; i++) {
        cin >> a[i];
        if (a[i] > mx) mx = a[i];
    }

    long long best_diff = 4e18;
    for (int iter = 0; iter < 10000; iter++) {
        long long cur_mn = a[0], cur_mx = a[0];
        int mn_idx = 0;
        for (int i = 1; i < n; i++) {
            if (a[i] < cur_mn) {
                cur_mn = a[i];
                mn_idx = i;
            }
            if (a[i] > cur_mx) {
                cur_mx = a[i];
            }
        }
        best_diff = min(best_diff, cur_mx - cur_mn);
        if (cur_mn >= mx) {
            break;
        }
        a[mn_idx] *= 2;
        if (a[mn_idx] > mx) mx = a[mn_idx];
    }

    cout << best_diff << "\n";
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int t;
    if (cin >> t) {
        while (t--) {
            solve();
        }
    }
    return 0;
}
