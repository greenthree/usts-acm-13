#include<bits/stdc++.h>
using namespace std;

int main()
{
    int n;
    long long S;
    if (!(cin >> n >> S)) return 0;
    vector<long long> a(n);
    long long total = 0, mx = 0;
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
        total += a[i];
        mx = max(mx, a[i]);
    }
    if (S == 0)
    {
        cout << 0 << endl;
        return 0;
    }
    if (total < S)
    {
        cout << -1 << endl;
        return 0;
    }
    for (long long x = 0; x <= mx; x++)
    {
        long long sum = 0;
        for (int i = 0; i < n; i++)
        {
            sum += min(a[i], x);
        }
        if (sum >= S)
        {
            cout << x << endl;
            return 0;
        }
    }
    cout << -1 << endl;
    return 0;
}
