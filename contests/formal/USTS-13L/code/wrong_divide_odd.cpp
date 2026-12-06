#include <bits/stdc++.h>

using namespace std;

// 错误思路：套用其它变体原题（允许除以 2）模板，盲目先将偶数全部除以 2 直到奇数
void solve() {
    int n;
    cin >> n;
    vector<long long> a(n);
    priority_queue<long long> pq;
    long long min_val = 4e18;

    for (int i = 0; i < n; i++) {
        cin >> a[i];
        while (a[i] % 2 == 0) {
            a[i] /= 2;
        }
        pq.push(a[i]);
        if (a[i] < min_val) {
            min_val = a[i];
        }
    }

    long long ans = pq.top() - min_val;
    while (!pq.empty()) {
        long long cur = pq.top();
        pq.pop();
        if (cur % 2 != 0) {
            break;
        }
        long long nxt = cur / 2;
        if (nxt < min_val) min_val = nxt;
        pq.push(nxt);
        ans = min(ans, pq.top() - min_val);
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
