#include<bits/stdc++.h>

using namespace std;

const double PI = acos(-1.0);

void solve()
{
    long long x1, y1, x2, y2;
    cin >> x1 >> y1 >> x2 >> y2;

    double best_area = -1;
    long long best_x3 = 0, best_y3 = 0;

    // 错误思路：使用 atan2 和 hypot 大量浮点三角运算在 [-450, 450] 暴力搜索，极度低效导致 TLE
    for (long long x3 = -450; x3 <= 450; x3++)
    {
        for (long long y3 = -450; y3 <= 450; y3++)
        {
            if ((x3 == x1 && y3 == y1) || (x3 == x2 && y3 == y2))
            {
                continue;
            }
            double a1 = atan2(y1 - y3, x1 - x3);
            double a2 = atan2(y2 - y3, x2 - x3);
            double diff = fabs(a1 - a2);
            while (diff > PI) diff = fabs(diff - 2 * PI);
            if (fabs(diff - PI / 2.0) < 1e-6)
            {
                double d1 = hypot(x3 - x1, y3 - y1);
                double d2 = hypot(x3 - x2, y3 - y2);
                double area = 0.5 * d1 * d2;
                if (best_area < 0 || area < best_area - 1e-7)
                {
                    best_area = area;
                    best_x3 = x3;
                    best_y3 = y3;
                }
            }
        }
    }

    if (best_area < 0)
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
