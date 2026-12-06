#include <bits/stdc++.h>
using namespace std;

// 边界层错解：t = 0 特判失误或循环减法在 t = 0 时多减
int main()
{
    long long t;
    cin >> t;
    if (t == 0)
    {
        cout << "0 0 1" << endl;
        return 0;
    }
    long long h = t / 3600;
    long long m = (t % 3600) / 60;
    long long s = t % 60;
    cout << h << " " << m << " " << s << endl;
    return 0;
}
