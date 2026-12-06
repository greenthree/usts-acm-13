#include <iostream>
#include <string>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string s;
    if (cin >> s) {
        string ans = "";
        for (char c : s) {
            if (ans.empty() || ans.back() != c) {
                ans += c;
            }
        }
        cout << ans << "\n";
    }
    return 0;
}
