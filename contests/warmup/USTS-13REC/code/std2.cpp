#include <iostream>
#include <vector>
#include <map>

using namespace std;

int main() {
    int n;
    if (!(cin >> n)) {
        return 0;
    }
    map<long long, long long> mp;
    for (int i = 0; i < n; i++) {
        long long x;
        cin >> x;
        mp[x]++;
    }
    vector<long long> ans;
    while (!mp.empty()) {
        auto it = mp.begin();
        long long x = it->first;
        long long c = it->second;
        mp.erase(it);
        if (c >= 2) {
            mp[x * 2] += c / 2;
        }
        if (c % 2 == 1) {
            ans.push_back(x);
        }
    }
    for (int i = 0; i < (int)ans.size(); i++) {
        cout << ans[i] << (i + 1 == (int)ans.size() ? "" : " ");
    }
    cout << "\n";
    return 0;
}
