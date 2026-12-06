#include <bits/stdc++.h>

using namespace std;

int main()
{
    int n;
    cin >> n;
    string s;
    cin >> s;

    vector<int> t(n);
    for (int i = 0; i < n; i++)
    {
        if (s[i] == 'R')
        {
            t[i] = 0;
        }
        else if (s[i] == 'G')
        {
            t[i] = 1;
        }
        else
        {
            t[i] = 2;
        }
    }

    int cur = t[0];
    for (int i = 1; i < n; i++)
    {
        int diff = (t[i] - (cur % 3) + 3) % 3;
        cur += diff;
    }

    // 错误思路：误以为只需从左到右单调不降即可满足条件，忽略了右侧对称性
    cout << cur << endl;

    return 0;
}
