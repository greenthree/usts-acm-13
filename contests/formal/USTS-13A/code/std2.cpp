#include <bits/stdc++.h>
using namespace std;

int main()
{
    long long t;
    cin >> t;
    long long s = t % 60;
    t /= 60;
    long long m = t % 60;
    long long h = t / 60;
    cout << h << " " << m << " " << s << endl;
    return 0;
}
