#include <bits/stdc++.h>
using namespace std;

int main()
{
    int n, q;
    cin >> n >> q;

    vector<long long> a(n + 1);
    for (int i = 1; i <= n; i++)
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
            // 忽视更新
        }
        else
        {
            int ans = 0;
            for (int j = 1; j <= n; j++)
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
