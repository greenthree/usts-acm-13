#include "testlib.h"
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    if (argc < 2) {
        cerr << "Usage: inmaker <type> [args...]" << endl;
        return 1;
    }

    string type = argv[1];

    if (type == "stress") {
        int T = rnd.next(1, 3);
        cout << T << "\n";
        for (int t = 0; t < T; t++) {
            int n = rnd.next(1, 30);
            cout << n << "\n";
            long long max_val = rnd.next(1LL, 1000000000LL);
            for (int i = 0; i < n; i++) {
                long long val = rnd.next(1LL, max_val);
                cout << val << (i + 1 < n ? " " : "\n");
            }
        }
    } else if (type == "no_reduction_killer") {
        // 定向击杀 wrong.cpp：向上追赶后极差接近 base，而回退一次后极差 <= 20
        int T = opt<int>(2);
        int total_n = opt<int>(3);
        int n_per_t = total_n / T;
        cout << T << "\n";
        for (int t = 0; t < T; t++) {
            int n = n_per_t;
            cout << n << "\n";
            long long base = rnd.next(800000000LL, 1000000000LL);
            vector<long long> a(n);
            a[0] = base;
            for (int i = 1; i < n; i++) {
                long long target = base - rnd.next(1LL, 20LL);
                if (target % 2 != 0) target--; // 保证偶数
                a[i] = target / 2;
            }
            shuffle(a.begin(), a.end());
            for (int i = 0; i < n; i++) {
                cout << a[i] << (i + 1 < n ? " " : "\n");
            }
        }
    } else if (type == "greedy_killer") {
        // 定向击杀 wrong2.cpp：单步局部翻倍最小值极差不降，但多步后极差极小
        int T = opt<int>(2);
        int total_n = opt<int>(3);
        int n_per_t = total_n / T;
        cout << T << "\n";
        for (int t = 0; t < T; t++) {
            int n = n_per_t;
            cout << n << "\n";
            vector<long long> a(n);
            for (int i = 0; i < n; i += 3) {
                long long x = rnd.next(100LL, 1000000LL);
                a[i] = 2 * x - 1;
                if (i + 1 < n) a[i + 1] = x + 1;
                if (i + 2 < n) a[i + 2] = x;
            }
            shuffle(a.begin(), a.end());
            for (int i = 0; i < n; i++) {
                cout << a[i] << (i + 1 < n ? " " : "\n");
            }
        }
    } else if (type == "powers_of_two") {
        // 全是 2 的幂次，答案恒为 0
        int T = opt<int>(2);
        int total_n = opt<int>(3);
        int n_per_t = total_n / T;
        cout << T << "\n";
        for (int t = 0; t < T; t++) {
            int n = n_per_t;
            cout << n << "\n";
            for (int i = 0; i < n; i++) {
                int p = rnd.next(0, 29);
                long long val = (1LL << p);
                cout << val << (i + 1 < n ? " " : "\n");
            }
        }
    } else if (type == "all_same") {
        // 全同，答案恒为 0
        int T = opt<int>(2);
        int total_n = opt<int>(3);
        int n_per_t = total_n / T;
        cout << T << "\n";
        for (int t = 0; t < T; t++) {
            int n = n_per_t;
            cout << n << "\n";
            long long val = rnd.next(1LL, 1000000000LL);
            for (int i = 0; i < n; i++) {
                cout << val << (i + 1 < n ? " " : "\n");
            }
        }
    } else if (type == "n_is_1") {
        // n = 1 边界
        int T = opt<int>(2);
        cout << T << "\n";
        for (int t = 0; t < T; t++) {
            cout << 1 << "\n";
            long long val = rnd.next(1LL, 1000000000LL);
            cout << val << "\n";
        }
    } else if (type == "extreme") {
        // 极值测试：1 与 10^9 混合
        int T = opt<int>(2);
        int total_n = opt<int>(3);
        int n_per_t = total_n / T;
        cout << T << "\n";
        for (int t = 0; t < T; t++) {
            int n = n_per_t;
            cout << n << "\n";
            for (int i = 0; i < n; i++) {
                long long val;
                int choice = rnd.next(1, 4);
                if (choice == 1) val = 1;
                else if (choice == 2) val = 1000000000LL;
                else if (choice == 3) val = rnd.next(1LL, 10LL);
                else val = rnd.next(999999900LL, 1000000000LL);
                cout << val << (i + 1 < n ? " " : "\n");
            }
        }
    } else if (type == "random") {
        // 随机数据
        int T = opt<int>(2);
        int total_n = opt<int>(3);
        long long max_val = opt<long long>(4);
        int n_per_t = total_n / T;
        cout << T << "\n";
        for (int t = 0; t < T; t++) {
            int n = n_per_t;
            cout << n << "\n";
            for (int i = 0; i < n; i++) {
                long long val = rnd.next(1LL, max_val);
                cout << val << (i + 1 < n ? " " : "\n");
            }
        }
    } else {
        cerr << "Unknown generator type: " << type << endl;
        return 1;
    }

    return 0;
}
