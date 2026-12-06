#include "testlib.h"
#include <iostream>
#include <vector>
#include <algorithm>
#include <string>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    string type = "random";
    if (argc > 1) {
        type = argv[1];
    }

    const long long LIMIT = 1000000000LL;
    vector<long long> vals(3);

    if (type == "hack_perm_cab") {
        vals = {200000000LL, 300000000LL, 100000000LL}; // c < a < b, a is mid
    } else if (type == "hack_pos_extreme") {
        vals = {1000000000LL, 999999999LL, 999999998LL};
    } else if (type == "hack_neg_extreme") {
        vals = {-1000000000LL, -999999999LL, -999999998LL};
    } else if (type == "hack_all_neg") {
        vals = {-1000000000LL, -500000000LL, -1LL};
    } else if (type == "overflow_pos") {
        long long base = LIMIT - 1000;
        long long a = rnd.next(base, LIMIT);
        long long b = rnd.next(base, LIMIT);
        while (b == a) b = rnd.next(base, LIMIT);
        long long c = rnd.next(base, LIMIT);
        while (c == a || c == b) c = rnd.next(base, LIMIT);
        vals = {a, b, c};
        shuffle(vals.begin(), vals.end());
    } else if (type == "overflow_neg") {
        long long base = -LIMIT + 1000;
        long long a = rnd.next(-LIMIT, base);
        long long b = rnd.next(-LIMIT, base);
        while (b == a) b = rnd.next(-LIMIT, base);
        long long c = rnd.next(-LIMIT, base);
        while (c == a || c == b) c = rnd.next(-LIMIT, base);
        vals = {a, b, c};
        shuffle(vals.begin(), vals.end());
    } else if (type == "descending") {
        long long a = rnd.next(-LIMIT, LIMIT);
        long long b = rnd.next(-LIMIT, LIMIT);
        while (b == a) b = rnd.next(-LIMIT, LIMIT);
        long long c = rnd.next(-LIMIT, LIMIT);
        while (c == a || c == b) c = rnd.next(-LIMIT, LIMIT);
        vals = {a, b, c};
        sort(vals.rbegin(), vals.rend()); // a > b > c
    } else if (type == "lexical") {
        // 构造字符串字典序中位数与数值中位数不一致的数据
        // 例如正数但长度不同：100, 20, 5 -> 数值序 5 < 20 < 100(居中20)，字典序 "100" < "20" < "5"(居中20或5)
        // 更好的例子：10, 2, 3 -> 数值居中 3，字典序 "10" < "2" < "3"，字典序居中 2
        // 或者：9, 80, 700 -> 数值居中 80，字典序 "700" < "80" < "9"，字典序居中 80
        // 生成使得字典序中位数 != 数值中位数的三元组
        while (true) {
            long long a = rnd.next(-1000LL, 1000LL);
            long long b = rnd.next(-1000LL, 1000LL);
            long long c = rnd.next(-1000LL, 1000LL);
            if (a == b || a == c || b == c) continue;
            vector<long long> num = {a, b, c};
            vector<string> str = {to_string(a), to_string(b), to_string(c)};
            sort(num.begin(), num.end());
            sort(str.begin(), str.end());
            if (to_string(num[1]) != str[1]) {
                vals = {a, b, c};
                shuffle(vals.begin(), vals.end());
                break;
            }
        }
    } else {
        // random
        long long a = rnd.next(-LIMIT, LIMIT);
        long long b = rnd.next(-LIMIT, LIMIT);
        while (b == a) b = rnd.next(-LIMIT, LIMIT);
        long long c = rnd.next(-LIMIT, LIMIT);
        while (c == a || c == b) c = rnd.next(-LIMIT, LIMIT);
        vals = {a, b, c};
        shuffle(vals.begin(), vals.end());
    }

    cout << vals[0] << " " << vals[1] << " " << vals[2] << endl;
    return 0;
}
