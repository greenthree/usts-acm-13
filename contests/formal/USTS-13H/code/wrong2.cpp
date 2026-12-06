#include <bits/stdc++.h>
using namespace std;

int main()
{
    long long n;
    cin >> n;

    long long p = 1;
    while (p < n && p <= 100000000LL)
    {
        p *= 10;
    }

    if (p >= n && p < 1000000000LL)
    {
        cout << p << endl;
    }
    else
    {
        cout << n << endl;
    }
    return 0;
}
