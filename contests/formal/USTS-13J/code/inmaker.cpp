#include "testlib.h"
#include <iostream>
#include <string>
#include <vector>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);
    string mode = (argc > 1 ? argv[1] : "stress");

    int n = rnd.next(1, 5);
    int m = rnd.next(1, 5);
    int k = rnd.next(0, 16);

    if (mode == "random" && argc >= 5) {
        n = atoi(argv[2]);
        m = atoi(argv[3]);
        k = atoi(argv[4]);
    }

    vector<string> g(n, string(m, '.'));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) {
            if ((i == 0 && j == 0) || (i == n - 1 && j == m - 1)) {
                g[i][j] = '.';
            } else {
                g[i][j] = (rnd.next(0, 3) == 0 ? '#' : '.');
            }
        }
    }

    cout << n << " " << m << " " << k << "\n";
    for (int i = 0; i < n; i++) {
        cout << g[i] << "\n";
    }
    return 0;
}
