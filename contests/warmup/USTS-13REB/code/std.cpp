#include <bits/stdc++.h>

using namespace std;

int main()
{
    int n, m;
    if (!(cin >> n >> m))
    {
        return 0;
    }

    vector<int> status(n + 1, 0);

    for (int i = 0; i < m; i++)
    {
        int d, p;
        cin >> d >> p;
        if (d == p)
        {
            status[p] = 2;
        }
        else if (status[p] == 0)
        {
            status[p] = 1;
        }
    }

    int on_time = 0;
    int makeup = 0;

    for (int i = 1; i <= n; i++)
    {
        if (status[i] == 2)
        {
            on_time++;
        }
        else if (status[i] == 1)
        {
            makeup++;
        }
    }

    double total = (double)on_time + (double)makeup / 3.0;
    cout << fixed << setprecision(2) << total << endl;

    return 0;
}
