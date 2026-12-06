#include "testlib.h"
#include <string>

using namespace std;

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);

    int n = inf.readInt(1, 5, "n");
    inf.readSpace();
    int m = inf.readInt(1, 5, "m");
    inf.readSpace();
    int k = inf.readInt(0, 16, "k");
    inf.readEoln();

    for (int i = 0; i < n; i++) {
        string s = inf.readToken(format("[.#]{%d}", m), format("row[%d]", i + 1));
        inf.readEoln();
        if (i == 0) {
            ensuref(s[0] == '.', "Start cell (1, 1) must be '.'");
        }
        if (i == n - 1) {
            ensuref(s[m - 1] == '.', "End cell (n, m) must be '.'");
        }
    }

    inf.readEof();
    return 0;
}
