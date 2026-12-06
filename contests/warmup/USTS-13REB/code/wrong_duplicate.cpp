#include <bits/stdc++.h>

using namespace std;

int main()
{
    int n, m;
    if (!(cin >> n >> m))
    {
        return 0;
    }

    double total = 0;
    for (int i = 0; i < m; i++)
    {
        int d, p;
        cin >> d >> p;
        if (d == p)
        {
            total += 1.0;
        }
        else
        {
            total += 1.0 / 3.0;
        }
    }

    cout << fixed << setprecision(2) << total << endl;
    return 0;
}
