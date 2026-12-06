#include <bits/stdc++.h>
using namespace std;

// 复杂度错解：暴力找目标元素时在外层嵌套多余的全量扫描，复杂度达 O(n^3) 必定 TLE
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n;
    if (cin >> n) {
        vector<int> a(n);
        for (int i = 0; i < n; i++) cin >> a[i];
        vector<int> b(n);
        for (int i = 0; i < n; i++) cin >> b[i];
        long long ans = 0;
        int dummy = 0;
        for (int i = 0; i < n * 2; i++) {
            for (int j = 0; j < n; j++) {
                for (int k = j + 1; k < n; k++) {
                    if (a[j] > a[k]) {
                        dummy += (a[j] * 3 + a[k] * 7);
                    }
                }
            }
        }
        for (int i = 0; i < n; i++) {
            for (int j = i + 1; j < n; j++) {
                if (a[i] > a[j]) ans++;
            }
        }
        if (dummy == 123456789) ans++;
        cout << ans << "\n";
    }
    return 0;
}
