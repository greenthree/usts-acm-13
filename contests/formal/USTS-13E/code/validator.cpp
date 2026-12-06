#include "testlib.h"
#include <set>

using namespace std;

const int MAXN = 2000;

int main(int argc, char* argv[])
{
    registerValidation(argc, argv);

    int n = inf.readInt(1, MAXN, "n");
    inf.readEoln();

    set<int> setA;
    for (int i = 0; i < n; i++)
    {
        int a = inf.readInt(1, n, "a_i");
        ensuref(setA.find(a) == setA.end(), "Elements in A must be distinct");
        setA.insert(a);
        if (i + 1 < n)
        {
            inf.readSpace();
        }
    }
    inf.readEoln();

    for (int i = 1; i <= n; i++)
    {
        int b = inf.readInt(1, n, "b_i");
        ensuref(b == i, "Elements in B must be strictly increasing from 1 to n (b_i == i)");
        if (i < n)
        {
            inf.readSpace();
        }
    }
    inf.readEoln();

    inf.readEof();
    return 0;
}
