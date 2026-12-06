#include <bits/stdc++.h>
using namespace std;

// 思路层错解：小时对 24 取模（时钟思维）
int main()
{
    long long t;
    cin >> t;
    long long h = (t / 3600) % 24;
    long long m = (t % 3600) / 60;
    long long s = t % 60;
    cout << h << " " << m << " " << s << endl;
    return 0;
}
