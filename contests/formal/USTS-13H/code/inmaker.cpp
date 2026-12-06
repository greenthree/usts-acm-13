#include "testlib.h"
#include <iostream>
#include <string>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    string type = argv[1];

    if (type == "manual") {
        long long val = opt<long long>(2);
        cout << val << endl;
    } else if (type == "power10") {
        int exp = opt<int>(2);
        long long val = 1;
        for (int i = 0; i < exp; i++) val *= 10;
        cout << val << endl;
    } else if (type == "power10_offset") {
        int exp = opt<int>(2);
        int offset = opt<int>(3);
        long long val = 1;
        for (int i = 0; i < exp; i++) val *= 10;
        val += offset;
        cout << val << endl;
    } else if (type == "random_range") {
        long long l = opt<long long>(2);
        long long r = opt<long long>(3);
        cout << rnd.next(l, r) << endl;
    } else if (type == "specific") {
        string sub = argv[2];
        if (sub == "all_nines") {
            cout << 999999999 << endl;
        } else if (sub == "killer_wrong2_1") {
            cout << 100000005 << endl;
        } else if (sub == "killer_wrong2_2") {
            cout << 599999999 << endl;
        } else if (sub == "killer_wrong2_3") {
            cout << 876543210 << endl;
        } else if (sub == "killer_wrong1_1") {
            cout << 100000001 << endl;
        } else if (sub == "killer_wrong1_2") {
            cout << 250000000 << endl;
        } else {
            cout << rnd.next(1, 999999999) << endl;
        }
    } else {
        cout << rnd.next(1, 999999999) << endl;
    }

    return 0;
}
