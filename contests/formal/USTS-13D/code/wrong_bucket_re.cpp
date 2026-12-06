#include <iostream>
#include <vector>
using namespace std;

// 实现层错解：误以为值域较小开桶数组统计，当 a_i = 10^9 时越界 RE
int bucket[1000005];

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (cin >> n >> q) {
        vector<int> a(n + 1);
        for (int i = 1; i <= n; i++) {
            cin >> a[i];
            bucket[a[i]]++; // a[i] = 10^9 越界
        }
        while (q--) {
            int op, val;
            cin >> op >> val;
            if (op == 1) {
                bucket[a[val]]--;
                a[val]++;
                bucket[a[val]]++;
            } else {
                int ans = 0;
                for (int i = val; i <= 1000000; i++) ans += bucket[i];
                cout << ans << "\n";
            }
        }
    }
    return 0;
}
