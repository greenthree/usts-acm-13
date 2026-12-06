#include "testlib.h"

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);

    int n = inf.readInt(1, 200000, "n");
    inf.readSpace();
    long long S = inf.readLong(0LL, 1000000000000000000LL, "S");
    inf.readEoln();

    for (int i = 0; i < n; i++) {
        inf.readInt(0, 1000000000, "a_i");
        if (i + 1 < n) {
            inf.readSpace();
        } else {
            inf.readEoln();
        }
    }
    inf.readEof();

    return 0;
}
