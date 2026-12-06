#include<bits/stdc++.h>

using namespace std;

const int MAXN = 100000;
int prime_factor_cnt[MAXN + 1];
int pref[MAXN + 1];

int main()
{
    int n, q;
    if (!(cin >> n >> q))
    {
        return 0;
    }

    for (int i = 2; i <= n; i++)
    {
        if (prime_factor_cnt[i] == 0)
        {
            for (int j = i; j <= n; j += i)
            {
                prime_factor_cnt[j]++;
            }
        }
    }

    // 错误点：只统计不同质因子个数等于 2，但未排除平方因子（例如把 12 = 2^2 * 3 误判为双生质数）
    for (int i = 1; i <= n; i++)
    {
        int is_twin = (prime_factor_cnt[i] == 2) ? 1 : 0;
        pref[i] = pref[i - 1] + is_twin;
    }

    for (int i = 0; i < q; i++)
    {
        int l, r;
        cin >> l >> r;
        cout << pref[r] - pref[l - 1] << "\n";
    }

    return 0;
}
