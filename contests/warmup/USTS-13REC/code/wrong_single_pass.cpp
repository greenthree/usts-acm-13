#include <iostream>
#include <vector>
#include <algorithm>

using namespace std;

int main() {
    int n;
    if (!(cin >> n)) {
        return 0;
    }
    vector<long long> a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i];
    }
    sort(a.begin(), a.end());
    vector<long long> ans;
    for (int i = 0; i < n; ) {
        if (i + 1 < n && a[i] == a[i + 1]) {
            ans.push_back(a[i] * 2);
            i += 2;
        } else {
            ans.push_back(a[i]);
            i++;
        }
    }
    sort(ans.begin(), ans.end());
    for (int i = 0; i < (int)ans.size(); i++) {
        cout << ans[i] << (i + 1 == (int)ans.size() ? "" : " ");
    }
    cout << "\n";
    return 0;
}
