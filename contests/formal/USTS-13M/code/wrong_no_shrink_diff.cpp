#include <bits/stdc++.h>

using namespace std;

// 错误思路：忽略“调整范围只能不断收缩”的核心限制，当成任意区间可以随意操作的差分贪心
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

    // 经典无约束区间加操作差分贪心（积木大赛模型）
    long long ans = t[0];
    for (int i = 1; i < n; i++)
    {
        if (t[i] > t[i - 1])
        {
            ans += (t[i] - t[i - 1]);
        }
    }

    cout << ans << endl;

    return 0;
}
