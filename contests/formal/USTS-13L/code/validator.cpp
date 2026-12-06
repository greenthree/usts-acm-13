#include "testlib.h"

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);

    int T = inf.readInt(1, 100, "T");
    inf.readEoln();

    int sum_n = 0;
    for (int t = 0; t < T; t++) {
        setTestCase(t + 1);
        int n = inf.readInt(1, 100000, "n");
        inf.readEoln();
        sum_n += n;
        ensuref(sum_n <= 200000, "sum of n exceeds 200000 (currently %d)", sum_n);

        for (int i = 0; i < n; i++) {
            inf.readInt(1, 1000000000, "a_i");
            if (i + 1 < n) {
                inf.readSpace();
            } else {
                inf.readEoln();
            }
        }
    }
    inf.readEof();

    return 0;
}
