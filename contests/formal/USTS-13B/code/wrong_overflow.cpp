#include <bits/stdc++.h>

using namespace std;

int main()
{
    int a, b, c;
    if (cin >> a >> b >> c)
    {
        if ((a - b) * (a - c) < 0)
        {
            cout << a << endl;
        }
        else if ((b - a) * (b - c) < 0)
        {
            cout << b << endl;
        }
        else
        {
            cout << c << endl;
        }
    }
    return 0;
}
