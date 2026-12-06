#include "testlib.h"
#include <string>

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);

    std::string s = inf.readToken("[a-z]{1,200000}", "s");
    inf.readEoln();
    inf.readEof();

    return 0;
}
