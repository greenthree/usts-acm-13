#include<bits/stdc++.h>

using namespace std;

void solve()
{
    long long x1, y1, x2, y2;
    cin >> x1 >> y1 >> x2 >> y2;

    long long dx = x2 - x1;
    long long dy = y2 - y1;

    long long best_area = -1;
    long long best_x3 = 0, best_y3 = 0;

    long long min_x = min(x1, x2) - llabs(dy) - 2;
    long long max_x = max(x1, x2) + llabs(dy) + 2;
    long long min_y = min(y1, y2) - llabs(dx) - 2;
    long long max_y = max(y1, y2) + llabs(dx) + 2;

    // 错误思路：使用浮点斜率乘积 k1 * k2 == -1 判断垂直，遇到横平竖直时发生除零错误，且存在浮点精度问题
    for (long long x3 = min_x; x3 <= max_x; x3++)
    {
        for (long long y3 = min_y; y3 <= max_y; y3++)
        {
            if ((x3 == x1 && y3 == y1) || (x3 == x2 && y3 == y2))
            {
                continue;
            }
            double k1 = (double)(y3 - y1) / (x3 - x1);
            double k2 = (double)(y3 - y2) / (x3 - x2);
            if (fabs(k1 * k2 + 1.0) < 1e-7)
            {
                long long area2 = llabs(dx * (y3 - y1) - dy * (x3 - x1));
                if (area2 > 0)
                {
                    if (best_area == -1 || area2 < best_area)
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
