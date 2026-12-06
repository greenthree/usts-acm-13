#include "testlib.h"
#include <iostream>
#include <vector>
#include <string>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    string mode = argv[1];

    if (mode == "hack_resort") {
        int n = 3000, q = 3000;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << (n - i) << (i == n ? "\n" : " ");
        }
        for (int i = 1; i < q; i++) {
            cout << 1 << " " << (i % n + 1) << "\n";
        }
        cout << 2 << " " << 100 << "\n";
        return 0;
    }

    if (mode == "hack_boundary_pn") {
        int n = 3000, q = 3000;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << 5 << (i == n ? "\n" : " ");
        }
        for (int i = 1; i <= q; i++) {
            if (i % 3 == 1) {
                cout << 1 << " " << 1 << "\n";
            } else if (i % 3 == 2) {
                cout << 1 << " " << n << "\n";
            } else {
                cout << 2 << " " << 6 << "\n";
            }
        }
        return 0;
    }

    if (mode == "hack_equal_x") {
        int n = 100, q = 100;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << (i % 2 == 0 ? 10 : 9) << (i == n ? "\n" : " ");
        }
        for (int i = 1; i <= q; i++) {
            if (i % 2 == 1) {
                int p = (i % n) + 1;
                cout << 1 << " " << p << "\n";
            } else {
                cout << 2 << " " << 10 << "\n";
            }
        }
        return 0;
    }

    if (mode == "extreme_min1") {
        int n = 1, q = 1;
        cout << n << " " << q << "\n";
        cout << 0 << "\n";
        cout << 2 << " " << 0 << "\n";
        return 0;
    }

    if (mode == "extreme_min2") {
        int n = 1, q = 5;
        cout << n << " " << q << "\n";
        cout << 0 << "\n";
        cout << 1 << " " << 1 << "\n";
        cout << 2 << " " << 1 << "\n";
        cout << 1 << " " << 1 << "\n";
        cout << 2 << " " << 2 << "\n";
        cout << 2 << " " << 3 << "\n";
        return 0;
    }

    if (mode == "extreme_zero") {
        int n = 3000, q = 3000;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << 0 << (i == n ? "\n" : " ");
        }
        for (int i = 1; i <= q; i++) {
            int op = (i % 2 == 1 ? 1 : 2);
            if (op == 1) {
                int p = rnd.next(1, n);
                cout << 1 << " " << p << "\n";
            } else {
                int x = rnd.next(0, 2);
                cout << 2 << " " << x << "\n";
            }
        }
        return 0;
    }

    if (mode == "extreme_max") {
        int n = 3000, q = 3000;
        long long max_val = 1000000000LL;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << max_val << (i == n ? "\n" : " ");
        }
        for (int i = 1; i <= q; i++) {
            int op = rnd.next(1, 2);
            if (op == 1) {
                int p = rnd.next(1, n);
                cout << 1 << " " << p << "\n";
            } else {
                long long x = rnd.next(max_val - 10, max_val);
                cout << 2 << " " << x << "\n";
            }
        }
        return 0;
    }

    if (mode == "strictly_kill1") {
        int n = 1000, q = 1000;
        long long c = rnd.next(100, 1000000);
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << c << (i == n ? "\n" : " ");
        }
        for (int i = 1; i <= q; i++) {
            cout << 2 << " " << c << "\n";
        }
        return 0;
    }

    if (mode == "strictly_kill2") {
        int n = 3000, q = 3000;
        long long c = 500000000LL;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << c << (i == n ? "\n" : " ");
        }
        for (int i = 1; i <= q; i++) {
            int op = rnd.next(1, 2);
            if (op == 1) {
                cout << 1 << " " << rnd.next(1, n) << "\n";
            } else {
                cout << 2 << " " << c << "\n";
            }
        }
        return 0;
    }

    if (mode == "ignore_update_kill1") {
        int n = 2000, q = 2000;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << 0 << (i == n ? "\n" : " ");
        }
        // First 1900 operations are op 1 on different elements
        for (int i = 1; i <= 1900; i++) {
            int p = (i % n) + 1;
            cout << 1 << " " << p << "\n";
        }
        for (int i = 1901; i <= q; i++) {
            cout << 2 << " " << 1 << "\n";
        }
        return 0;
    }

    if (mode == "ignore_update_kill2") {
        int n = 3000, q = 3000;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << 5 << (i == n ? "\n" : " ");
        }
        for (int i = 1; i <= q; i++) {
            if (i % 2 == 1) {
                cout << 1 << " " << (i / 2) % n + 1 << "\n";
            } else {
                cout << 2 << " " << 6 << "\n";
            }
        }
        return 0;
    }

    if (mode == "index_kill1") {
        int n = 3000, q = 3000;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << 0 << (i == n ? "\n" : " ");
        }
        // Heavily modify index 1 and index n
        for (int i = 1; i <= q; i++) {
            if (i % 2 == 1) {
                int p = (rnd.next(0, 1) == 0 ? 1 : n);
                cout << 1 << " " << p << "\n";
            } else {
                cout << 2 << " " << 1 << "\n";
            }
        }
        return 0;
    }

    if (mode == "index_kill2") {
        int n = 100, q = 200;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << 0 << (i == n ? "\n" : " ");
        }
        for (int i = 1; i <= 100; i++) {
            cout << 1 << " " << n << "\n";
        }
        for (int i = 101; i <= q; i++) {
            cout << 2 << " " << (i - 100) << "\n";
        }
        return 0;
    }

    if (mode == "random") {
        int n = opt<int>(2);
        int q = opt<int>(3);
        long long max_val = opt<long long>(4);
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << rnd.next(0LL, max_val) << (i == n ? "\n" : " ");
        }
        int count2 = 0;
        for (int i = 1; i <= q; i++) {
            int op;
            if (i == q && count2 == 0) {
                op = 2;
            } else {
                op = rnd.next(1, 2);
            }
            if (op == 1) {
                int p = rnd.next(1, n);
                cout << 1 << " " << p << "\n";
            } else {
                count2++;
                long long x = rnd.next(0LL, max_val + 50);
                cout << 2 << " " << x << "\n";
            }
        }
        return 0;
    }

    if (mode == "stress") {
        int n = rnd.next(1, 50);
        int q = rnd.next(1, 50);
        long long max_val = 30;
        cout << n << " " << q << "\n";
        for (int i = 1; i <= n; i++) {
            cout << rnd.next(0LL, max_val) << (i == n ? "\n" : " ");
        }
        int count2 = 0;
        for (int i = 1; i <= q; i++) {
            int op;
            if (i == q && count2 == 0) {
                op = 2;
            } else {
                op = rnd.next(1, 2);
            }
            if (op == 1) {
                cout << 1 << " " << rnd.next(1, n) << "\n";
            } else {
                count2++;
                cout << 2 << " " << rnd.next(0LL, max_val + 10) << "\n";
            }
        }
        return 0;
    }

    return 0;
}
