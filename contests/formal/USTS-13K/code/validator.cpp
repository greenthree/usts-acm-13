#include "testlib.h"
#include <set>

using namespace std;

const int MAXN = 5000;
const int MAXV = 1000000;

int main(int argc, char* argv[])
{
    registerValidation(argc, argv);

    int n = inf.readInt(1, MAXN, "n");
    inf.readEoln();

    set<int> setA;
    for (int i = 0; i < n; i++)
    {
        int a = inf.readInt(-MAXV, MAXV, "a_i");
        ensuref(setA.find(a) == setA.end(), "Elements in A must be distinct");
        setA.insert(a);
        if (i + 1 < n)
        {
            inf.readSpace();
        }
    }
    inf.readEoln();

    set<int> setB;
    for (int i = 0; i < n; i++)
    {
        int b = inf.readInt(-MAXV, MAXV, "b_i");
        ensuref(setB.find(b) == setB.end(), "Elements in B must be distinct");
        setB.insert(b);
        if (i + 1 < n)
        {
            inf.readSpace();
        }
    }
    inf.readEoln();

    inf.readEof();
    return 0;
}
