#include <iostream>
#include <vector>
#include <queue>

using namespace std;

int main() {
    int n;
    if (!(cin >> n)) {
        return 0;
    }
    priority_queue<long long, vector<long long>, greater<long long>> pq;
    for (int i = 0; i < n; i++) {
        long long x;
        cin >> x;
        pq.push(x);
    }
    vector<long long> ans;
    while (!pq.empty()) {
        long long cur = pq.top();
        pq.pop();
        if (!pq.empty() && pq.top() == cur) {
            pq.pop();
            pq.push(cur * 2);
        } else {
            ans.push_back(cur);
        }
    }
    for (int i = 0; i < (int)ans.size(); i++) {
        cout << ans[i] << (i + 1 == (int)ans.size() ? "" : " ");
    }
    cout << "\n";
    return 0;
}
