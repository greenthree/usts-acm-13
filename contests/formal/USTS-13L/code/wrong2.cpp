#include <iostream>
#include <vector>
#include <algorithm>

using namespace std;

// 假算法 2：局部单步贪心，每次只翻倍当前最小值；一旦极差不严格减小即退出
void solve() {
    int n;
    cin >> n;
    vector<long long> a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i];
    }

    auto get_diff = [&]() {
        long long mn = a[0], mx = a[0];
        for (int i = 1; i < n; i++) {
            if (a[i] < mn) mn = a[i];
            if (a[i] > mx) mx = a[i];
        }
        return mx - mn;
    };

    long long best_diff = get_diff();
    for (int step = 0; step < 100; step++) {
        int min_idx = 0;
        for (int i = 1; i < n; i++) {
            if (a[i] < a[min_idx]) {
                min_idx = i;
            }
        }

        a[min_idx] *= 2;
        long long cur_diff = get_diff();
        if (cur_diff < best_diff) {
            best_diff = cur_diff;
        } else {
            break;
        }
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
