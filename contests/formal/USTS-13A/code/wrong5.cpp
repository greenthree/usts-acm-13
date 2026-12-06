#include <bits/stdc++.h>
using namespace std;

// 实现层错解：使用单精度浮点数 float 运算，大数时精度丢失
int main()
{
    float t;
    cin >> t;
    long long h = t / 3600.0f;
    float rem = t - h * 3600.0f;
    long long m = rem / 60.0f;
    long long s = rem - m * 60.0f;
    cout << h << " " << m << " " << s << endl;
    return 0;
}
