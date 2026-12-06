#include <bits/stdc++.h>

using namespace std;

// 错误实现：C++ 负数取模未加模数转正，导致 diff 出现负数破坏循环增量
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
        int diff = (t[i] - a[i - 1]) % 3; // 负数取模产生负数错误
        a[i] = a[i - 1] + diff;
    }

    vector<int> b(n);
    b[n - 1] = t[n - 1];
    for (int i = n - 2; i >= 0; i--)
    {
        int diff = (t[i] - b[i + 1]) % 3;
        b[i] = b[i + 1] + diff;
    }

    int ans = 2e9;
    for (int i = 0; i < n; i++)
    {
        ans = min(ans, max(a[i], b[i]));
    }

    cout << ans << endl;

    return 0;
}
