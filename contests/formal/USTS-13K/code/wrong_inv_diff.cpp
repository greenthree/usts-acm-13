#include<bits/stdc++.h>

using namespace std;

long long count_inv(const vector<int>& v)
{
    int n = v.size();
    long long cnt = 0;
    for (int i = 0; i < n; i++)
    {
        for (int j = i + 1; j < n; j++)
        {
            if (v[i] > v[j])
            {
                cnt++;
            }
        }
    }
    return cnt;
}

int main()
{
    int n;
    cin >> n;

    vector<int> a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
    }

    vector<int> b(n);
    for (int i = 0; i < n; i++)
    {
        cin >> b[i];
    }

    // 错误思路：盲目猜测最小操作次数为两序列各自逆序对数之差的绝对值
    long long ans = llabs(count_inv(a) - count_inv(b));

    cout << ans << endl;

    return 0;
}
