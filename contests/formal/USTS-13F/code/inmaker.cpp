#include "testlib.h"
#include <iostream>
#include <string>
#include <vector>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    string mode = argv[1];

    if (mode == "boundary") {
        int n = opt<int>(2);
        int q = opt<int>(3);
        println(n, q);
        for (int i = 0; i < q; i++) {
            int l = rnd.next(1, n);
            int r = rnd.next(l, n);
            println(l, r);
        }
    } else if (mode == "allow_same_killer") {
        // 生成的查询区间只包含质数的平方（如 4, 9, 25, 49, 121, 169 等）
        // 正确的双生质数数量应为 0，若错误允许 p == q 则会输出 > 0
        int n = 10000;
        vector<int> squares = {4, 9, 25, 49, 121, 169, 289, 361, 529, 841, 961, 1369, 1681, 1849, 2209, 2809, 3481, 3721, 4489, 5041, 5329, 6241, 6889, 7921, 9409};
        int q = squares.size();
        println(n, q);
        for (int sq : squares) {
            println(sq, sq);
        }
    } else if (mode == "no_square_killer") {
        // 生成的查询区间只包含含有平方因子的非双生数（如 12 = 2^2*3, 18 = 2*3^2, 20 = 2^2*5, 45 = 3^2*5, 50 = 2*5^2, 75, 98 等）
        // 正确数量为 0，若仅检查不同质因子个数为 2 而不检查平方因子则会被 WA 击杀
        int n = 10000;
        vector<int> nums = {12, 18, 20, 28, 44, 45, 50, 63, 75, 98, 99, 117, 147, 153, 175, 242, 245, 275, 338, 363, 405, 507, 578, 605, 675};
        int q = nums.size();
        println(n, q);
        for (int x : nums) {
            println(x, x);
        }
    } else if (mode == "off_by_one_killer") {
        // 生成的查询区间全部为形如 [twin, twin] 的单点查询，且 twin 是确凿的双生质数
        // 正确答案必须全部为 1，若写成 pref[r] - pref[l] 会全部得到 0
        int n = 50000;
        vector<int> twins = {6, 10, 14, 15, 21, 22, 26, 33, 34, 35, 38, 39, 46, 51, 55, 57, 58, 62, 65, 69, 77, 82, 85, 86, 87, 91, 93, 94, 95};
        int q = twins.size();
        println(n, q);
        for (int tw : twins) {
            println(tw, tw);
        }
    } else if (mode == "brute_killer") {
        // 大数据区间全覆盖，击杀暴力 O((r-l+1)*sqrt(n)) 算法
        int n = 100000;
        int q = 100000;
        println(n, q);
        for (int i = 0; i < q; i++) {
            int l = rnd.next(1, 100);
            int r = rnd.next(n - 100, n);
            println(l, r);
        }
    } else if (mode == "random") {
        int n = opt<int>(2);
        int q = opt<int>(3);
        println(n, q);
        for (int i = 0; i < q; i++) {
            int l = rnd.next(1, n);
            int r = rnd.next(1, n);
            if (l > r) swap(l, r);
            println(l, r);
        }
    } else if (mode == "stress") {
        // 用于对拍，生成小到中等范围以便快速差分
        int n = rnd.next(1, 2000);
        int q = rnd.next(1, 100);
        println(n, q);
        for (int i = 0; i < q; i++) {
            int l = rnd.next(1, n);
            int r = rnd.next(1, n);
            if (l > r) swap(l, r);
            println(l, r);
        }
    }

    return 0;
}
