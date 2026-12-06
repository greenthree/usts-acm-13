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

    // 错误思路：误以为 C 必然落在输入的坐标范围 [-100, 100] 之内
    for (long long x3 = -100; x3 <= 100; x3++)
    {
        for (long long y3 = -100; y3 <= 100; y3++)
        {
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
