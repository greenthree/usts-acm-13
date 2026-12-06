#include <bits/stdc++.h>
using namespace std;

// 实现层错解：使用 16 位 short 存储秒数，在 t > 32767 时发生整型溢出
int main()
{
    short t;
    cin >> t;
    int h = t / 3600;
    int m = (t % 3600) / 60;
    int s = t % 60;
    cout << h << " " << m << " " << s << endl;
    return 0;
}
