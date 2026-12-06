#include <iostream>
#include <string>
#include <algorithm>

using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    string s;
    if (cin >> s) {
        s.erase(unique(s.begin(), s.end()), s.end());
        cout << s << "\n";
    }
    return 0;
}
