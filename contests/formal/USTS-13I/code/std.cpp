#include<bits/stdc++.h>

using namespace std;

void solve()
{
    long long x1, y1, x2, y2;
    cin >> x1 >> y1 >> x2 >> y2;

    long long dx = x2 - x1;
    long long dy = y2 - y1;

    long long limit2 = dx * dx + dy * dy;
    long long R = (long long)sqrt(limit2) + 2;

    long long min_x = (x1 + x2 - R - 1) / 2;
    long long max_x = (x1 + x2 + R + 2) / 2;

    long long best_area = -1;
    long long best_x3 = 0, best_y3 = 0;

    for (long long x3 = min_x; x3 <= max_x; x3++)
    {
        long long rem = dy * dy - 4 * (x3 - x1) * (x3 - x2);
        if (rem < 0)
        {
            continue;
        }
        long long s = (long long)round(sqrt(rem));
        if (s * s != rem)
        {
            continue;
        }
        for (int sign = -1; sign <= 1; sign += 2)
        {
            long long val = (y1 + y2) + sign * s;
            if (val % 2 == 0)
            {
                long long y3 = val / 2;
                if ((x3 == x1 && y3 == y1) || (x3 == x2 && y3 == y2))
                {
                    continue;
                }
                long long dot = (x3 - x1) * (x3 - x2) + (y3 - y1) * (y3 - y2);
                if (dot != 0)
                {
                    continue;
                }
                long long area2 = llabs(dx * (y3 - y1) - dy * (x3 - x1));
                if (area2 > 0)
                {
                    if (best_area == -1 || area2 < best_area || (area2 == best_area && (x3 < best_x3 || (x3 == best_x3 && y3 < best_y3))))
                    {
                        best_area = area2;
                        best_x3 = x3;
                        best_y3 = y3;
                    }
                }
            }
        }
    }

    if (best_area == -1)
    {
        cout << -1 << endl;
    }
    else
    {
        cout << best_x3 << " " << best_y3 << endl;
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
