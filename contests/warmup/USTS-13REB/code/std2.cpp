#include <bits/stdc++.h>

using namespace std;

int main()
{
    int n, m;
    if (!(cin >> n >> m))
    {
        return 0;
    }

    vector<bool> has_on_time(n + 1, false);
    vector<bool> has_any_ac(n + 1, false);

    for (int i = 0; i < m; i++)
    {
        int d, p;
        cin >> d >> p;
        if (d == p)
        {
            has_on_time[p] = true;
        }
        has_any_ac[p] = true;
    }

    int on_time_count = 0;
    int any_ac_count = 0;

    for (int i = 1; i <= n; i++)
    {
        if (has_on_time[i])
        {
            on_time_count++;
        }
        if (has_any_ac[i])
        {
            any_ac_count++;
        }
    }

    int makeup_count = any_ac_count - on_time_count;
    double ans = on_time_count + makeup_count / 3.0;

    cout << fixed << setprecision(2) << ans << endl;

    return 0;
}
