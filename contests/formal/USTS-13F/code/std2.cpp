#include<bits/stdc++.h>

using namespace std;

const int MAXN = 100000;
int prime_factor_cnt[MAXN + 1];
bool has_square[MAXN + 1];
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
            if (1LL * i * i <= n)
            {
                long long sq = 1LL * i * i;
                for (long long j = sq; j <= n; j += sq)
                {
                    has_square[j] = true;
                }
            }
        }
    }

    for (int i = 1; i <= n; i++)
    {
        int is_twin = (prime_factor_cnt[i] == 2 && !has_square[i]) ? 1 : 0;
        pref[i] = pref[i - 1] + is_twin;
    }

    for (int i = 0; i < q; i++)
    {
        int l, r;
        cin >> l >> r;
        cout << pref[r] - pref[l - 1] << endl;
    }

    return 0;
}
