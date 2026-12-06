#include <iostream>
#include <vector>
#include <queue>
#include <algorithm>

using namespace std;

// 错误实现：使用全局优先队列但多测之间忘记清空，导致后续测试数据答案完全混乱
priority_queue<pair<long long, long long>> pq;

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

    // 忘记清空全局 pq
    long long min_val = 4e18;

    for (int i = 0; i < n; i++) {
        long long cur = a[i];
        while (cur < max_orig) {
            cur *= 2;
        }
        pq.push({cur, a[i]});
        if (cur < min_val) {
            min_val = cur;
        }
    }

    long long ans = pq.top().first - min_val;

    while (!pq.empty()) {
        auto [cur, orig] = pq.top();
        pq.pop();

        if (cur == orig) {
            break;
        }

        long long nxt = cur / 2;
        if (nxt < min_val) {
            min_val = nxt;
        }
        pq.push({nxt, orig});

        long long cur_diff = pq.top().first - min_val;
        if (cur_diff < ans) {
            ans = cur_diff;
        }
    }

    cout << ans << "\n";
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
