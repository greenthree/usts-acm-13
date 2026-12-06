#include "testlib.h"
#include <iostream>
#include <vector>
#include <string>

using namespace std;

void gen_case(int x1, int y1, int x2, int y2) {
    cout << x1 << " " << y1 << " " << x2 << " " << y2 << "\n";
}

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    string mode = argv[1];

    if (mode == "stress") {
        int T = rnd.next(1, 10);
        cout << T << "\n";
        for (int i = 0; i < T; i++) {
            int x1 = rnd.next(-100, 100);
            int y1 = rnd.next(-100, 100);
            int x2 = rnd.next(-100, 100);
            int y2 = rnd.next(-100, 100);
            while (x1 == x2 && y1 == y2) {
                x2 = rnd.next(-100, 100);
                y2 = rnd.next(-100, 100);
            }
            gen_case(x1, y1, x2, y2);
        }
        return 0;
    }

    if (mode == "extreme_min") {
        vector<vector<int>> cases = {
            {0, 0, 1, 0},
            {0, 0, 0, 1},
            {-100, -100, -100, -99},
            {100, 100, 99, 100},
            {0, 0, 1, 1},
            {0, 0, 2, 0},
            {0, 0, 0, 2},
            {-50, -50, -49, -49}
        };
        cout << cases.size() << "\n";
        for (auto& c : cases) {
            gen_case(c[0], c[1], c[2], c[3]);
        }
        return 0;
    }

    if (mode == "extreme_max") {
        vector<vector<int>> cases = {
            {-100, -100, 100, 100},
            {-100, 100, 100, -100},
            {-100, 0, 100, 0},
            {0, -100, 0, 100},
            {-100, -100, 100, -100},
            {-100, 100, 100, 100},
            {-100, -100, 100, 99},
            {-99, 100, 100, -99}
        };
        cout << cases.size() << "\n";
        for (auto& c : cases) {
            gen_case(c[0], c[1], c[2], c[3]);
        }
        return 0;
    }

    if (mode == "box_corners_killer") {
        // Cases where box corners either give -1 (while solutions exist)
        // or where oblique integer points give strictly smaller area than box corners!
        vector<vector<int>> cases = {
            {0, 0, 5, 0},       // horizontal, length 5: has solution (1, 2), box corner gives -1
            {0, 0, 10, 0},      // horizontal, length 10: has solution
            {0, 0, 13, 0},      // horizontal, length 13: has solution
            {0, 0, 25, 0},      // horizontal, length 25: has solution
            {0, 0, 3, 4},       // box corner area 6, but (4, 2) has area 5!
            {0, 0, 6, 8},       // box corner area 24, smaller area exists
            {0, 0, 5, 12},      // 5-12-13 triangle
            {10, 20, 13, 24},   // shifted (3, 4)
            {-20, -30, -15, -30}, // horizontal shifted length 5
            {0, 0, 0, 5},       // vertical, length 5
            {0, 0, 0, 13},      // vertical, length 13
            {-50, -50, -45, -50} // horizontal length 5
        };
        cout << cases.size() << "\n";
        for (auto& c : cases) {
            gen_case(c[0], c[1], c[2], c[3]);
        }
        return 0;
    }

    if (mode == "no_solution_killer") {
        // Segments with NO non-degenerate integer point on the circle
        vector<vector<int>> cases = {
            {0, 0, 1, 0},
            {0, 0, 3, 0},
            {0, 0, 7, 0},
            {0, 0, 9, 0},
            {0, 0, 11, 0},
            {0, 0, 0, 1},
            {0, 0, 0, 3},
            {0, 0, 0, 7},
            {0, 0, 0, 11},
            {-10, 0, -9, 0},
            {50, 50, 53, 50},
            {-80, 20, -73, 20}
        };
        cout << cases.size() << "\n";
        for (auto& c : cases) {
            gen_case(c[0], c[1], c[2], c[3]);
        }
        return 0;
    }

    if (mode == "random") {
        int T = atoi(argv[2]);
        int lim = atoi(argv[3]);
        cout << T << "\n";
        for (int i = 0; i < T; i++) {
            int x1 = rnd.next(-lim, lim);
            int y1 = rnd.next(-lim, lim);
            int x2 = rnd.next(-lim, lim);
            int y2 = rnd.next(-lim, lim);
            while (x1 == x2 && y1 == y2) {
                x2 = rnd.next(-lim, lim);
                y2 = rnd.next(-lim, lim);
            }
            gen_case(x1, y1, x2, y2);
        }
        return 0;
    }

    quitf(_fail, "Unknown mode: %s", mode.c_str());
    return 0;
}
