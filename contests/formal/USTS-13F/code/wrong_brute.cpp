#include<bits/stdc++.h>

using namespace std;

// 暴力判别单个数是否为两个不同质数的乘积
bool is_twin_prime_prod(int x)
{
    if (x < 6) return false;
    int p = -1;
    for (int i = 2; 1LL * i * i <= x; i++)
    {
        if (x % i == 0)
        {
            p = i;
            break;
        }
    }
    if (p == -1) return false; // 本身是质数
    int q = x / p;
    if (p == q) return false; // 两个质因数相同
    // 检查 q 是否也是质数
    for (int i = 2; 1LL * i * i <= q; i++)
    {
        if (q % i == 0) return false;
    }
    return true;
}

int main()
{
    int n, q;
    if (!(cin >> n >> q))
    {
        return 0;
    }

    // 每次询问暴力统计区间内的每个数
    for (int i = 0; i < q; i++)
    {
        int l, r;
        cin >> l >> r;
        int ans = 0;
        for (int x = l; x <= r; x++)
        {
            if (is_twin_prime_prod(x))
            {
                ans++;
            }
        }
        cout << ans << "\n";
    }

    return 0;
}
