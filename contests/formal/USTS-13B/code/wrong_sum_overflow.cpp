#include <bits/stdc++.h>
using namespace std;

// 实现层错解：使用 float 累加三数之和再减去最值，大数时精度丢失
int main()
{
    long long a, b, c;
    if (cin >> a >> b >> c)
    {
        long long mx = max({a, b, c});
        long long mn = min({a, b, c});
        float sum = (float)a + (float)b + (float)c;
        long long mid = (long long)round(sum) - mx - mn;
        cout << mid << endl;
    }
    return 0;
}
