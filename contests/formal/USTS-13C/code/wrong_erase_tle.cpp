#include <iostream>
#include <string>
using namespace std;

// 复杂度错解：使用 string::erase 原地暴力删除相邻相同字符，O(|s|^2) TLE
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    string s;
    if (cin >> s) {
        size_t i = 0;
        while (i + 1 < s.size()) {
            if (s[i] == s[i + 1]) {
                s.erase(i + 1, 1);
            } else {
                i++;
            }
        }
        cout << s << "\n";
    }
    return 0;
}
