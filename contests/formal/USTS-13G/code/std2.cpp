#include<bits/stdc++.h>
using namespace std;

int main()
{
    int n;
    long long S;
    cin >> n >> S;

    vector<long long> a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
    }

    if (S == 0)
    {
        cout << 0 << endl;
        return 0;
    }

    sort(a.begin(), a.end());

    vector<long long> pref(n + 1, 0);
    for (int i = 0; i < n; i++)
    {
        pref[i + 1] = pref[i] + a[i];
    }

    if (pref[n] < S)
    {
        cout << -1 << endl;
        return 0;
    }

    long long left = 0;
    long long right = a[n - 1];
    long long ans = right;

    while (left <= right)
    {
        long long mid = left + (right - left) / 2;
        int count_less_equal = upper_bound(a.begin(), a.end(), mid) - a.begin();
        long long current_sum = pref[count_less_equal] + (long long)(n - count_less_equal) * mid;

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
