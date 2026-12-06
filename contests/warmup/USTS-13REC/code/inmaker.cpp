#include "testlib.h"
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>
#include <set>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);
    string mode = (argc > 1 ? argv[1] : "random");

    int n = 100000;
    vector<long long> a;

    if (mode == "overflow") {
        if (argc > 3) n = atoi(argv[3]);
        else n = 100000;
        long long min_val = 800000000LL;
        long long max_val = 1000000000LL;
        if (argc > 5) {
            min_val = stoll(argv[4]);
            max_val = stoll(argv[5]);
        }
        a.resize(n);
        for (int i = 0; i < n; i++) {
            a[i] = rnd.next(min_val, max_val);
        }
    } else if (mode == "cascade") {
        if (argc > 3) n = atoi(argv[3]);
        else n = 65536;
        long long val = 1LL;
        if (argc > 4) val = stoll(argv[4]);
        a.assign(n, val);
    } else if (mode == "boundary") {
        string sub = (argc > 3 ? argv[3] : "n1");
        if (sub == "n1") {
            n = 1;
            a = {1LL};
        } else if (sub == "n2_same") {
            n = 2;
            a = {1000000000LL, 1000000000LL};
        } else if (sub == "n2_diff") {
            n = 2;
            a = {1000000000LL, 999999999LL};
        } else {
            n = 1;
            a = {1000000000LL};
        }
    } else if (mode == "distinct") {
        if (argc > 3) n = atoi(argv[3]);
        else n = 10000;
        long long max_val = 1000000000LL;
        if (argc > 4) max_val = stoll(argv[4]);
        set<long long> st;
        while ((int)st.size() < n) {
            st.insert(rnd.next(1LL, max_val));
        }
        a.assign(st.begin(), st.end());
        shuffle(a.begin(), a.end());
    } else if (mode == "powers") {
        if (argc > 3) n = atoi(argv[3]);
        else n = 100000;
        int max_p = (argc > 4 ? atoi(argv[4]) : 29);
        long long odd = (argc > 5 ? stoll(argv[5]) : 1LL);
        a.resize(n);
        for (int i = 0; i < n; i++) {
            int p = rnd.next(0, max_p);
            long long val = odd * (1LL << p);
            if (val > 1000000000LL) val = odd;
            a[i] = val;
        }
    } else { // random
        if (argc > 3) n = atoi(argv[3]);
        else n = 100000;
        long long min_val = 1LL;
        long long max_val = 1000000000LL;
        if (argc > 5) {
            min_val = stoll(argv[4]);
            max_val = stoll(argv[5]);
        }
        a.resize(n);
        for (int i = 0; i < n; i++) {
            a[i] = rnd.next(min_val, max_val);
        }
    }

    cout << n << "\n";
    for (int i = 0; i < n; i++) {
        cout << a[i] << (i + 1 == n ? "" : " ");
    }
    cout << "\n";
    return 0;
}
