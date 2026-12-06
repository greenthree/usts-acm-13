#include <iostream>
#include <vector>
using namespace std;

// 复杂度错解：每次修改后用冒泡排序重排整个数组以图快速统计，O(q * n^2) TLE
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (cin >> n >> q) {
        vector<int> a(n + 1);
        for (int i = 1; i <= n; i++) cin >> a[i];
        while (q--) {
            int op, val;
            cin >> op >> val;
            if (op == 1) {
                a[val]++;
                for (int i = 1; i <= n; i++) {
                    for (int j = 1; j < n; j++) {
                        if (a[j] > a[j + 1]) swap(a[j], a[j + 1]);
                    }
                }
            } else {
                int ans = 0;
                for (int i = 1; i <= n; i++) {
                    if (a[i] >= val) {
                        ans = n - i + 1;
                        break;
                    }
                }
                cout << ans << "\n";
            }
        }
    }
    return 0;
}
