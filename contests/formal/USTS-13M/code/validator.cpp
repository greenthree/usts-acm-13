#include "testlib.h"

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);

    int n = inf.readInt(1, 1000000, "n");
    inf.readEoln();

    std::string s = inf.readToken("[RGB]+", "s");
    inf.readEoln();
    inf.readEof();

    ensuref((int)s.size() == n, "String length must be %d, but found %d", n, (int)s.size());

    return 0;
}
