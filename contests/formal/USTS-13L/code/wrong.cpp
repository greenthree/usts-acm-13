#include <iostream>
#include <vector>
#include <algorithm>

using namespace std;

// 假算法 1：只向上追赶到 >= max(a)，不进行回退除以 2
void solve() {
    int n;
    cin >> n;
    vector<long long> a(n);
    long long max_orig = 0;
    for (int i = 0; i < n; i++) {
        cin >> a[i];
        if (a[i] > max_orig) {
            max_orig = a[i];
        }
    }

    long long cur_max = 0;
    long long cur_min = 4e18;
    for (int i = 0; i < n; i++) {
        long long cur = a[i];
        while (cur < max_orig) {
            cur *= 2;
        }
        if (cur > cur_max) cur_max = cur;
        if (cur < cur_min) cur_min = cur;
    }

    cout << cur_max - cur_min << "\n";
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
