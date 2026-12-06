#include<bits/stdc++.h>

using namespace std;

// 错误实现：未进行坐标离散化，直接以元素值作为数组下标，在输入包含负数时产生越界 RE / 崩溃
int pos_a[2000005];
int pos_b[2000005];

int main()
{
    int n;
    cin >> n;

    vector<int> a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
        pos_a[a[i]] = i; // 遇到负数 a[i] < 0 发生负下标越界崩溃
    }

    vector<int> b(n);
    for (int i = 0; i < n; i++)
    {
        cin >> b[i];
        pos_b[b[i]] = i;
    }

    sort(a.begin(), a.end());
    sort(b.begin(), b.end());

    vector<int> target(n);
    for (int k = 0; k < n; k++)
    {
        target[pos_a[a[k]]] = pos_b[b[k]];
    }

    long long ans = 0;
    for (int i = 0; i < n; i++)
    {
        for (int j = i + 1; j < n; j++)
        {
            if (target[i] > target[j])
            {
                ans++;
            }
        }
    }

    cout << ans << endl;

    return 0;
}
