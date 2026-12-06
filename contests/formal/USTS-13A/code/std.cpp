#include <bits/stdc++.h>
using namespace std;

int main()
{
    long long t;
    cin >> t;
    long long h = t / 3600;
    long long m = (t % 3600) / 60;
    long long s = t % 60;
    cout << h << " " << m << " " << s << endl;
    return 0;
}
