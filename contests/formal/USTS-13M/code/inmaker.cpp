#include "testlib.h"
#include <iostream>
#include <string>
#include <vector>

using namespace std;

const char COLORS[] = {'R', 'G', 'B'};

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    string type = argv[1];

    if (type == "stress") {
        int n = rnd.next(1, 1000);
        cout << n << "\n";
        string s(n, ' ');
        for (int i = 0; i < n; i++) {
            s[i] = COLORS[rnd.next(0, 2)];
        }
        cout << s << "\n";
    } else if (type == "manual_str") {
        string s = argv[2];
        cout << s.length() << "\n";
        cout << s << "\n";
    } else if (type == "pure") {
        int n = opt<int>(2);
        char c = argv[3][0];
        cout << n << "\n";
        cout << string(n, c) << "\n";
    } else if (type == "random") {
        int n = opt<int>(2);
        cout << n << "\n";
        string s(n, ' ');
        for (int i = 0; i < n; i++) {
            s[i] = COLORS[rnd.next(0, 2)];
        }
        cout << s << "\n";
    } else if (type == "prefix_killer") {
        int n = opt<int>(2);
        cout << n << "\n";
        string s(n, 'R');
        // 开头是 B，然后交替，后面全是 R，使得峰顶在最左边，左往右贪心会失效
        s[0] = 'B';
        for (int i = 1; i < min(n, 20); i++) {
            s[i] = (i % 2 == 1) ? 'R' : 'B';
        }
        cout << s << "\n";
    } else if (type == "mid_killer") {
        int n = opt<int>(2);
        cout << n << "\n";
        string s(n, 'R');
        // 前面 80% 全是 R，后面 20% 充满激烈的 RGB 交替，使得最优峰顶在最前面，中点处累积了极大的数值
        int split = n * 4 / 5;
        for (int i = split; i < n; i++) {
            s[i] = COLORS[rnd.next(0, 2)];
        }
        cout << s << "\n";
    } else if (type == "repeat") {
        int n = opt<int>(2);
        string pat = argv[3];
        cout << n << "\n";
        string s(n, ' ');
        int m = pat.length();
        for (int i = 0; i < n; i++) {
            s[i] = pat[i % m];
        }
        cout << s << "\n";
    } else {
        quitf(_fail, "unknown generator type: %s", type.c_str());
    }

    return 0;
}
