#include "testlib.h"
#include <cmath>
#include <algorithm>

using namespace std;

long long get_min_area2(long long x1, long long y1, long long x2, long long y2) {
    long long dx = x2 - x1;
    long long dy = y2 - y1;
    long long limit2 = dx * dx + dy * dy;
    long long R = (long long)sqrt(limit2) + 2;
    long long min_x = (x1 + x2 - R - 1) / 2;
    long long max_x = (x1 + x2 + R + 2) / 2;

    long long best_area = -1;

    for (long long x3 = min_x; x3 <= max_x; x3++) {
        long long rem = dy * dy - 4 * (x3 - x1) * (x3 - x2);
        if (rem < 0) continue;
        long long s = (long long)round(sqrt(rem));
        if (s * s != rem) continue;
        for (int sign = -1; sign <= 1; sign += 2) {
            long long val = (y1 + y2) + sign * s;
            if (val % 2 == 0) {
                long long y3 = val / 2;
                if ((x3 == x1 && y3 == y1) || (x3 == x2 && y3 == y2)) continue;
                long long dot = (x3 - x1) * (x3 - x2) + (y3 - y1) * (y3 - y2);
                if (dot != 0) continue;
                long long area2 = llabs(dx * (y3 - y1) - dy * (x3 - x1));
                if (area2 > 0) {
                    if (best_area == -1 || area2 < best_area) {
                        best_area = area2;
                    }
                }
            }
        }
    }
    return best_area;
}

int main(int argc, char* argv[]) {
    registerTestlibCmd(argc, argv);

    int T = inf.readInt();

    for (int t = 1; t <= T; t++) {
        setTestCase(t);
        long long x1 = inf.readInt();
        long long y1 = inf.readInt();
        long long x2 = inf.readInt();
        long long y2 = inf.readInt();

        long long target_area2 = get_min_area2(x1, y1, x2, y2);

        // Check ans (jury output)
        if (target_area2 == -1) {
            int ans_val = ans.readInt();
            ensuref(ans_val == -1, "Jury must output -1 when no solution exists at testcase %d", t);
        } else {
            long long ans_x3 = ans.readInt();
            long long ans_y3 = ans.readInt();
            long long jdot = (ans_x3 - x1) * (ans_x3 - x2) + (ans_y3 - y1) * (ans_y3 - y2);
            ensuref(jdot == 0, "Jury output does not form a right triangle with hypotenuse AB at testcase %d", t);
            ensuref(!(ans_x3 == x1 && ans_y3 == y1) && !(ans_x3 == x2 && ans_y3 == y2), "Jury output is degenerate at testcase %d", t);
            long long jarea2 = llabs((x2 - x1) * (ans_y3 - y1) - (y2 - y1) * (ans_x3 - x1));
            ensuref(jarea2 == target_area2, "Jury area %lld does not match theoretical minimum area %lld at testcase %d", jarea2, target_area2, t);
        }

        // Check ouf (contestant output)
        if (target_area2 == -1) {
            int ouf_val = ouf.readInt();
            if (ouf_val != -1) {
                quitf(_wa, "No solution exists, but contestant did not output -1 at testcase %d", t);
            }
        } else {
            int first_token = ouf.readInt();
            if (first_token == -1 && (ouf.seekEoln() || ouf.seekEof())) {
                quitf(_wa, "Solution exists, but contestant output -1 at testcase %d", t);
            }
            long long ouf_x3 = first_token;
            long long ouf_y3 = ouf.readInt();

            if ((ouf_x3 == x1 && ouf_y3 == y1) || (ouf_x3 == x2 && ouf_y3 == y2)) {
                quitf(_wa, "Contestant point C (%lld, %lld) coincides with vertex A or B at testcase %d", ouf_x3, ouf_y3, t);
            }

            long long dot = (ouf_x3 - x1) * (ouf_x3 - x2) + (ouf_y3 - y1) * (ouf_y3 - y2);
            if (dot != 0) {
                quitf(_wa, "Contestant point C (%lld, %lld) does not form a right angle with hypotenuse AB at testcase %d", ouf_x3, ouf_y3, t);
            }

            long long ouf_area2 = llabs((x2 - x1) * (ouf_y3 - y1) - (y2 - y1) * (ouf_x3 - x1));
            if (ouf_area2 == 0) {
                quitf(_wa, "Contestant triangle is degenerate (collinear) at testcase %d", t);
            }

            if (ouf_area2 > target_area2) {
                quitf(_wa, "Contestant triangle double area %lld is strictly greater than minimum %lld at testcase %d", ouf_area2, target_area2, t);
            }
            if (ouf_area2 < target_area2) {
                quitf(_fail, "Contestant found strictly smaller area %lld than minimum %lld at testcase %d", ouf_area2, target_area2, t);
            }
        }
    }

    if (!ans.seekEof()) {
        quitf(_fail, "answer file has extra content");
    }
    if (!ouf.seekEof()) {
        quitf(_wa, "extra output in contestant output");
    }

    quitf(_ok, "all %d test cases passed", T);
}
