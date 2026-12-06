#include <bits/stdc++.h>
using namespace std;

// 思路层错解：直接用 t / 60 作为分钟数，未排除小时所占的分钟数
int main()
{
    long long t;
    cin >> t;
    long long h = t / 3600;
    long long m = t / 60;
    long long s = t % 60;
    cout << h << " " << m << " " << s << endl;
    return 0;
}
