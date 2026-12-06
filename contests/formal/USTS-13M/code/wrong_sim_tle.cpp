#include <bits/stdc++.h>

using namespace std;

// 错误思路：通过暴力循环每次扫描不匹配的最长收缩区间进行原地字符数组修改，复杂度 O(n * ans)，n=10^6 时严重 TLE
int main()
{
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    cin >> n;
    string target;
    cin >> target;

    string cur(n, 'R');
    char next_color[256];
    next_color['R'] = 'G';
    next_color['G'] = 'B';
    next_color['B'] = 'R';

    int cur_l = 0, cur_r = n - 1;
    long long ans = 0;

    while (cur != target)
    {
        while (cur_l <= cur_r && cur[cur_l] == target[cur_l]) cur_l++;
        while (cur_l <= cur_r && cur[cur_r] == target[cur_r]) cur_r--;
        if (cur_l > cur_r) break;

        // 原地逐个字符暴力循环加 1
        for (int i = cur_l; i <= cur_r; i++)
        {
            cur[i] = next_color[(unsigned char)cur[i]];
        }
        ans++;
    }

    cout << ans << "\n";

    return 0;
}
