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

    // 错误点：从 i 开始枚举，把两个相同质数的平方（如 4, 9, 25）也算作了双生质数
    for (size_t i = 0; i < primes.size(); i++)
    {
        long long u = primes[i];
        if (u * u > n)
        {
            break;
        }
        for (size_t j = i; j < primes.size(); j++)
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
        cout << pref[r] - pref[l - 1] << "\n";
    }

    return 0;
}
