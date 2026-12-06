#include <bits/stdc++.h>
using namespace std;

// 实现层错解：求最大值初值设为 0，全负数时出错
int main()
{
    long long a, b, c;
    if (cin >> a >> b >> c)
    {
        long long mx = 0; // 错误初值
        if (a > mx) mx = a;
        if (b > mx) mx = b;
        if (c > mx) mx = c;
        long long mn = min({a, b, c});
        long long mid = a + b + c - mx - mn;
        cout << mid << endl;
    }
    return 0;
}
