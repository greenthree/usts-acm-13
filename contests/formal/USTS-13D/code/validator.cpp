#include "testlib.h"

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);

    int n = inf.readInt(1, 3000, "n");
    inf.readSpace();
    int q = inf.readInt(1, 3000, "q");
    inf.readEoln();

    for (int i = 1; i <= n; i++) {
        inf.readInt(0, 1000000000, format("a[%d]", i));
        if (i < n) {
            inf.readSpace();
        } else {
            inf.readEoln();
        }
    }

    int count2 = 0;
    for (int i = 1; i <= q; i++) {
        int op = inf.readInt(1, 2, format("op[%d]", i));
        inf.readSpace();
        if (op == 1) {
            inf.readInt(1, n, format("p[%d]", i));
        } else {
            inf.readInt(0, 1000000000, format("x[%d]", i));
            count2++;
        }
        inf.readEoln();
    }

    ensuref(count2 >= 1, "At least one operation 2 must exist");
    inf.readEof();

    return 0;
}
