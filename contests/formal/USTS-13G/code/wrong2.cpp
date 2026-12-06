#include<bits/stdc++.h>
using namespace std;

int main()
{
    int n;
    long long S;
    cin >> n >> S;

    vector<long long> a(n);
    long long total = 0;
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
        total += a[i];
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

    long long ans = (S + n - 1) / n;
    cout << ans << endl;
    return 0;
}
