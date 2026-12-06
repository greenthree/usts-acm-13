#include "testlib.h"

int main(int argc, char* argv[])
{
    registerValidation(argc, argv);
    int n = inf.readInt(1, 16, "n");
    inf.readSpace();
    int W = inf.readInt(1, 100, "W");
    inf.readEoln();
    for (int i = 0; i < n; i++)
    {
        inf.readInt(1, W, "a_i");
        if (i + 1 < n)
        {
            inf.readSpace();
        }
        else
        {
            inf.readEoln();
        }
    }
    inf.readEof();
    return 0;
}
