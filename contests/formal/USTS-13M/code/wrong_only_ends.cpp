#include <bits/stdc++.h>

using namespace std;

// 错误思路：只考虑从左到右收缩 (a[n-1]) 或从右到左收缩 (b[0]) 两种单向情况，未枚举中间峰值
int main()
{
    int n;
    cin >> n;
    string s;
    cin >> s;

    vector<int> t(n);
    for (int i = 0; i < n; i++)
    {
        if (s[i] == 'R') t[i] = 0;
        else if (s[i] == 'G') t[i] = 1;
        else t[i] = 2;
    }

    vector<int> a(n);
    a[0] = t[0];
    for (int i = 1; i < n; i++)
    {
        int diff = (t[i] - (a[i - 1] % 3) + 3) % 3;
        a[i] = a[i - 1] + diff;
    }

    vector<int> b(n);
    b[n - 1] = t[n - 1];
    for (int i = n - 2; i >= 0; i--)
    {
        int diff = (t[i] - (b[i + 1] % 3) + 3) % 3;
        b[i] = b[i + 1] + diff;
    }

    int ans = min(a[n - 1], b[0]);

    cout << ans << endl;

    return 0;
}
