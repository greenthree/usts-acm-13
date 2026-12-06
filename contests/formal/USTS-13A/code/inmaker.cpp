#include "testlib.h"
#include <iostream>
#include <string>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);
    string type = argv[1];

    long long t = 0;
    if (type == "zero") {
        t = 0;
    } else if (type == "small") {
        t = rnd.next(0, 59);
    } else if (type == "minute") {
        t = rnd.next(60, 3599);
    } else if (type == "exact_hour") {
        long long max_h = 1000000000LL / 3600LL;
        long long h = rnd.next(1LL, max_h);
        t = h * 3600LL;
    } else if (type == "exact_minute") {
        long long max_m = 1000000000LL / 60LL;
        long long m = rnd.next(1LL, max_m);
        t = m * 60LL;
    } else if (type == "overflow") {
        t = rnd.next(32768LL, 1000000000LL);
    } else if (type == "max") {
        t = 1000000000LL;
    } else if (type == "hack_mod24") {
        t = 86400LL;
    } else if (type == "hack_formula") {
        t = 7325LL;
    } else if (type == "hack_float") {
        t = 999999999LL;
    } else if (type == "hack_3600") {
        t = 3600LL;
    } else if (type == "large") {
        t = rnd.next(900000000LL, 1000000000LL);
    } else { // random
        t = rnd.next(0LL, 1000000000LL);
    }

    cout << t << "\n";
    return 0;
}
