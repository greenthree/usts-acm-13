#include <iostream>
#include <vector>
#include <algorithm>

using namespace std;

struct Event {
    long long val;
    int id;

    bool operator<(const Event& other) const {
        return val < other.val;
    }
};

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

    vector<Event> events;
    events.reserve(2 * n);

    for (int i = 0; i < n; i++) {
        long long cur = a[i];
        while (cur < max_orig) {
            cur *= 2;
        }
        events.push_back({cur, i});
        if (cur > a[i]) {
            events.push_back({cur / 2, i});
        }
    }

    sort(events.begin(), events.end());

    vector<int> cnt(n, 0);
    int distinct_count = 0;
    int l = 0;
    long long ans = 4e18;
    int m = events.size();

    for (int r = 0; r < m; r++) {
        int r_id = events[r].id;
        if (cnt[r_id] == 0) {
            distinct_count++;
        }
        cnt[r_id]++;

        while (distinct_count == n) {
            long long diff = events[r].val - events[l].val;
            if (diff < ans) {
                ans = diff;
            }
            int l_id = events[l].id;
            cnt[l_id]--;
            if (cnt[l_id] == 0) {
                distinct_count--;
            }
            l++;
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
