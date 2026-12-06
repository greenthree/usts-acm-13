#include <iostream>
#include <string>
#include <vector>

using namespace std;

// 思路层错解：全局去重（误将“相邻去重”理解为“整串去重/字符唯一化”）
int main() {
    string s;
    if (cin >> s) {
        vector<bool> vis(26, false);
        string ans = "";
        for (char c : s) {
            if (!vis[c - 'a']) {
                vis[c - 'a'] = true;
                ans += c;
            }
        }
        cout << ans << "\n";
    }
    return 0;
}
