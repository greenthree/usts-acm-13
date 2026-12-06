#include <iostream>
#include <string>
using namespace std;

// 思路层错解：连续相同字符超过 2 个时只跳过一次，导致长度 >= 3 的连续段残留重复字符
int main() {
    string s;
    if (cin >> s) {
        string ans = "";
        for (size_t i = 0; i < s.size(); ++i) {
            ans += s[i];
            if (i + 1 < s.size() && s[i] == s[i + 1]) {
                i++;
            }
        }
        cout << ans << "\n";
    }
    return 0;
}
