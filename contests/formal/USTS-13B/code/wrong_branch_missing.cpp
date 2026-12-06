#include <bits/stdc++.h>
using namespace std;

// 思路层错解：手写分类讨论时漏掉一种大小关系分支 (如 c < a && a < b)
int main()
{
    long long a, b, c;
    if (cin >> a >> b >> c)
    {
        if (b < a && a < c)
        {
            cout << a << endl;
        }
        else if ((a < b && b < c) || (c < b && b < a))
        {
            cout << b << endl;
        }
        else if ((a < c && c < b) || (b < c && c < a))
        {
            cout << c << endl;
        }
        else
        {
            cout << b << endl; // 兜底出错
        }
    }
    return 0;
}
