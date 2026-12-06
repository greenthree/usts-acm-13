#include "testlib.h"

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);

    long long a = inf.readLong(-1000000000LL, 1000000000LL, "a");
    inf.readSpace();
    long long b = inf.readLong(-1000000000LL, 1000000000LL, "b");
    inf.readSpace();
    long long c = inf.readLong(-1000000000LL, 1000000000LL, "c");
    inf.readEoln();
    inf.readEof();

    ensuref(a != b && a != c && b != c, "a, b, and c must be pairwise distinct");
    return 0;
}
