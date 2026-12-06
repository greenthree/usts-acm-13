#include<bits/stdc++.h>
using namespace std;

int main()
{
    int n;
    long long S;
    cin >> n >> S;

    vector<long long> a(n);
    long long total = 0;
    long long mx = 0;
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

    long long left = 0;
    long long right = max(0LL, mx - 2);
    long long ans = right;

    while (left <= right)
    {
        long long mid = left + (right - left) / 2;
        long long current_sum = 0;
        for (int i = 0; i < n; i++)
        {
            current_sum += min(a[i], mid);
        }

        if (current_sum >= S)
        {
            ans = mid;
            right = mid - 1;
        }
        else
        {
            left = mid + 1;
        }
    }

    cout << ans << endl;
    return 0;
}
