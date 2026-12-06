#include <bits/stdc++.h>
using namespace std;

int main()
{
    int n, q;
    cin >> n >> q;

    vector<long long> a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
    }

    for (int i = 0; i < q; i++)
    {
        int op;
        long long x;
        cin >> op >> x;
        if (op == 1)
        {
            if (x < n)
            {
                a[x]++;
            }
        }
        else
        {
            int ans = 0;
            for (int j = 0; j < n; j++)
            {
                if (a[j] >= x)
                {
                    ans++;
                }
            }
            cout << ans << "\n";
        }
    }

    return 0;
}
