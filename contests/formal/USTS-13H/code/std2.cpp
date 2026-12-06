#include <bits/stdc++.h>
using namespace std;

long long calc_sum(long long val)
{
    long long res = 0;
    long long tmp = val;
    while (tmp > 0)
    {
        res += tmp % 10;
        tmp /= 10;
    }
    return res;
}

int main()
{
    long long n;
    cin >> n;

    long long ans = n;
    long long best_sum = calc_sum(n);

    long long base = 1;
    for (int i = 0; i < 9; i++)
    {
        long long rem = n % (base * 10);
        long long digit = rem / base;
        if (digit < 9)
        {
            long long cand = (n / (base * 10)) * (base * 10) + (digit + 1) * base;
            if (cand < 1000000000LL)
            {
                long long s = calc_sum(cand);
                if (s < best_sum || (s == best_sum && cand < ans))
                {
                    best_sum = s;
                    ans = cand;
                }
            }
        }
        base *= 10;
    }

    cout << ans << endl;
    return 0;
}
