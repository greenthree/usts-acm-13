#include <iostream>
#include <vector>
#include <queue>
#include <algorithm>

using namespace std;

// 错误实现：使用小根堆正向贪心翻倍最小值，但未开 long long，当数值翻倍达到 2e9 以上时溢出为负数
void solve() {
    int n;
    cin >> n;
    priority_queue<int, vector<int>, greater<int>> pq;
    int cur_max = 0;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        pq.push(x);
        if (x > cur_max) cur_max = x;
    }

    int best_diff = cur_max - pq.top();

    // 尝试持续翻倍最小值以寻求更小极差
    for (int step = 0; step < 2 * n + 60; step++) {
        int cur_min = pq.top();
        pq.pop();
        int nxt = cur_min * 2; // 溢出点！
        if (nxt > cur_max) cur_max = nxt;
        pq.push(nxt);

        int diff = cur_max - pq.top();
        if (diff < best_diff) {
            best_diff = diff;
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
