#include <bits/stdc++.h>

using namespace std;

int main()
{
    long long a, b, c;
    if (cin >> a >> b >> c)
    {
        long long sum = a + b + c;
        long long mx = max({a, b, c});
        long long mn = min({a, b, c});
        cout << sum - mx - mn << endl;
    }
    return 0;
}
