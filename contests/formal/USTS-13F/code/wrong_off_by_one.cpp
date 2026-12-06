#include<bits/stdc++.h>

using namespace std;

const int MAXN = 100000;
bool is_prime[MAXN + 1];
int is_twin[MAXN + 1];
int pref[MAXN + 1];
vector<int> primes;

int main()
{
    int n, q;
    if (!(cin >> n >> q))
    {
        return 0;
    }

    for (int i = 2; i <= n; i++)
    {
        is_prime[i] = true;
    }

    for (int i = 2; 1LL * i * i <= n; i++)
    {
        if (is_prime[i])
        {
            for (int j = i * i; j <= n; j += i)
            {
                is_prime[j] = false;
            }
        }
    }

    for (int i = 2; i <= n; i++)
    {
        if (is_prime[i])
        {
            primes.push_back(i);
        }
    }

    for (size_t i = 0; i < primes.size(); i++)
    {
        long long u = primes[i];
        if (u * u > n)
        {
            break;
        }
        for (size_t j = i + 1; j < primes.size(); j++)
        {
            long long prod = u * primes[j];
            if (prod > n)
            {
                break;
            }
            is_twin[prod] = 1;
        }
    }

    for (int i = 1; i <= n; i++)
    {
        pref[i] = pref[i - 1] + is_twin[i];
    }

    for (int i = 0; i < q; i++)
    {
        int l, r;
        cin >> l >> r;
        // 错误点：前缀和区间差分写错成 pref[r] - pref[l]，漏掉了 l 自身的统计
        cout << pref[r] - pref[l] << "\n";
    }

    return 0;
}
