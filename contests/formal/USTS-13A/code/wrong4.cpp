#include <bits/stdc++.h>
using namespace std;

// 思路层错解：秒公式写错成 s = t % 3600
int main()
{
    long long t;
    cin >> t;
    long long h = t / 3600;
    long long m = (t % 3600) / 60;
    long long s = t % 3600;
    cout << h << " " << m << " " << s << endl;
    return 0;
}
