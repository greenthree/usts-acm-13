#include "testlib.h"

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);

    int T = inf.readInt(1, 100, "T");
    inf.readEoln();

    for (int t = 1; t <= T; t++) {
        setTestCase(t);
        int x1 = inf.readInt(-100, 100, "x_1");
        inf.readSpace();
        int y1 = inf.readInt(-100, 100, "y_1");
        inf.readSpace();
        int x2 = inf.readInt(-100, 100, "x_2");
        inf.readSpace();
        int y2 = inf.readInt(-100, 100, "y_2");
        inf.readEoln();

        ensuref(!(x1 == x2 && y1 == y2), "Points A and B must be distinct in test case %d", t);
    }

    inf.readEof();
    return 0;
}
