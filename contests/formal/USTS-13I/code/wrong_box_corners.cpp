#include<bits/stdc++.h>

using namespace std;

void solve()
{
    long long x1, y1, x2, y2;
    cin >> x1 >> y1 >> x2 >> y2;

    if (x1 == x2 || y1 == y2)
    {
        cout << -1 << endl;
    }
    else
    {
        cout << x1 << " " << y2 << endl;
    }
}

int main()
{
    int T;
    cin >> T;
    while (T--)
    {
        solve();
    }
    return 0;
}
