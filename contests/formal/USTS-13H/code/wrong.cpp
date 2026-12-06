#include <bits/stdc++.h>
using namespace std;

int main()
{
    long long n;
    cin >> n;

    long long p = 1;
    while (p < n)
    {
        p *= 10;
    }

    cout << p << endl;
    return 0;
}
