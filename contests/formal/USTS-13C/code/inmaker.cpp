#include "testlib.h"
#include <iostream>
#include <string>
#include <vector>

using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    string type = argv[1];

    if (type == "single") {
        char c = argv[2][0];
        cout << c << "\n";
    } else if (type == "hack_odd_even") {
        cout << "aaabbbbaaa\n";
    } else if (type == "hack_ababa") {
        cout << "ababa\n";
    } else if (type == "same") {
        int n = opt<int>(2);
        char c = argv[3][0];
        cout << string(n, c) << "\n";
    } else if (type == "diff_cycle") {
        int n = opt<int>(2);
        string alphabet = argv[3];
        string s = "";
        s.reserve(n);
        int m = alphabet.size();
        for (int i = 0; i < n; i++) {
            s += alphabet[i % m];
        }
        cout << s << "\n";
    } else if (type == "diff_alt") {
        int n = opt<int>(2);
        char c1 = argv[3][0];
        char c2 = argv[4][0];
        string s = "";
        s.reserve(n);
        for (int i = 0; i < n; i++) {
            s += (i % 2 == 0 ? c1 : c2);
        }
        cout << s << "\n";
    } else if (type == "long_blocks") {
        int total_len = opt<int>(2);
        int num_blocks = opt<int>(3);
        string s = "";
        s.reserve(total_len);
        int rem = total_len;
        char prev = ' ';
        for (int i = 0; i < num_blocks; i++) {
            int len = (i == num_blocks - 1) ? rem : rnd.next(1, rem - (num_blocks - 1 - i));
            rem -= len;
            char c;
            do {
                c = rnd.next('a', 'z');
            } while (c == prev);
            prev = c;
            s.append(len, c);
        }
        cout << s << "\n";
    } else if (type == "short_blocks") {
        int total_len = opt<int>(2);
        int min_block = opt<int>(3);
        int max_block = opt<int>(4);
        string s = "";
        s.reserve(total_len);
        char prev = ' ';
        while ((int)s.size() < total_len) {
            int len = rnd.next(min_block, max_block);
            if ((int)s.size() + len > total_len) {
                len = total_len - s.size();
            }
            char c;
            do {
                c = rnd.next('a', 'z');
            } while (c == prev);
            prev = c;
            s.append(len, c);
        }
        cout << s << "\n";
    } else if (type == "random") {
        int n = opt<int>(2);
        int char_set_size = opt<int>(3);
        string s = "";
        s.reserve(n);
        for (int i = 0; i < n; i++) {
            s += (char)('a' + rnd.next(0, char_set_size - 1));
        }
        cout << s << "\n";
    } else if (type == "kill_global") {
        int n = opt<int>(2);
        string base = argv[3];
        string s = "";
        s.reserve(n);
        int m = base.size();
        for (int i = 0; i < n; i++) {
            s += base[i % m];
        }
        cout << s << "\n";
    } else if (type == "kill_tail") {
        int n = opt<int>(2);
        string s = "";
        s.reserve(n);
        for (int i = 0; i < n - 100; i++) {
            s += (char)('a' + rnd.next(0, 3));
        }
        s.append(100, 'z');
        cout << s << "\n";
    } else if (type == "stress") {
        int mode = rnd.next(1, 5);
        int n = rnd.next(1, 1000);
        string s = "";
        if (mode == 1) {
            // all same
            char c = rnd.next('a', 'z');
            s = string(n, c);
        } else if (mode == 2) {
            // small charset random
            int cs = rnd.next(2, 4);
            for (int i = 0; i < n; i++) {
                s += (char)('a' + rnd.next(0, cs - 1));
            }
        } else if (mode == 3) {
            // alternating
            char c1 = rnd.next('a', 'z');
            char c2;
            do { c2 = rnd.next('a', 'z'); } while (c2 == c1);
            for (int i = 0; i < n; i++) {
                s += (i % 2 == 0 ? c1 : c2);
            }
        } else if (mode == 4) {
            // blocks
            char prev = ' ';
            while ((int)s.size() < n) {
                int len = rnd.next(1, 20);
                if ((int)s.size() + len > n) len = n - s.size();
                char c;
                do { c = rnd.next('a', 'z'); } while (c == prev);
                prev = c;
                s.append(len, c);
            }
        } else {
            // full alphabet random
            for (int i = 0; i < n; i++) {
                s += (char)('a' + rnd.next(0, 25));
            }
        }
        cout << s << "\n";
    }

    return 0;
}
