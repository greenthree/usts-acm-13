#include<bits/stdc++.h>

using namespace std;

void solve()
{
    long long x1, y1, x2, y2;
    cin >> x1 >> y1 >> x2 >> y2;

    long long dx = x2 - x1;
    long long dy = y2 - y1;

    long long min_x = min(x1, x2) - llabs(dy) - 2;
    long long max_x = max(x1, x2) + llabs(dy) + 2;
    long long min_y = min(y1, y2) - llabs(dx) - 2;
    long long max_y = max(y1, y2) + llabs(dx) + 2;

    // 错误实现：未过滤 C 与 A、B 重合的情况，导致输出面积为 0 的退化三角形
    for (long long x3 = min_x; x3 <= max_x; x3++)
    {
        for (long long y3 = min_y; y3 <= max_y; y3++)
        {
            long long dot = (x3 - x1) * (x3 - x2) + (y3 - y1) * (y3 - y2);
            if (dot == 0)
            {
                cout << x3 << " " << y3 << endl;
                return;
            }
        }
    }

    cout << -1 << endl;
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
