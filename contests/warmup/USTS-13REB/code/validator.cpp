#include "testlib.h"

using namespace std;

int main(int argc, char* argv[])
{
    registerValidation(argc, argv);

    int n = inf.readInt(1, 100000, "n");
    inf.readSpace();
    int m = inf.readInt(1, 100000, "m");
    inf.readEoln();

    for (int i = 1; i <= m; i++)
    {
        int d = inf.readInt(1, n, "d_j");
        inf.readSpace();
        int p = inf.readInt(1, d, "p_j");
        inf.readEoln();
    }

    inf.readEof();
    return 0;
}
