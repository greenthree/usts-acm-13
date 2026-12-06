#include "testlib.h"
#include <iostream>
#include <string>
#include <vector>

using namespace std;

int main(int argc, char* argv[])
{
    registerGen(argc, argv, 1);
    string mode = (argc > 1 ? argv[1] : "stress");

    int n = rnd.next(1, 16);
    int W = rnd.next(1, 100);

    if (mode == "random" && argc >= 4)
    {
        n = atoi(argv[2]);
        W = atoi(argv[3]);
    }

    cout << n << " " << W << "\n";
    for (int i = 0; i < n; i++)
    {
        int a = rnd.next(1, W);
        cout << a << (i + 1 == n ? "\n" : " ");
    }
    return 0;
}
