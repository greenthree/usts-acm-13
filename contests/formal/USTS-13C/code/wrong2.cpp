#include <iostream>
#include <string>

using namespace std;

// 实现层错解：循环判断 s[i] != s[i+1]，漏掉了字符串末尾的连续段字符
int main() {
    string s;
    if (cin >> s) {
        for (size_t i = 0; i + 1 < s.size(); ++i) {
            if (s[i] != s[i + 1]) {
                cout << s[i];
            }
        }
        cout << "\n";
    }
    return 0;
}
