#include<bits/stdc++.h>

using namespace std;

int main()
{
    int n;
    cin >> n;

    vector<pair<int, int>> a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i].first;
        a[i].second = i;
    }

    vector<pair<int, int>> b(n);
    for (int i = 0; i < n; i++)
    {
        cin >> b[i].first;
        b[i].second = i;
    }

    sort(a.begin(), a.end());
    sort(b.begin(), b.end());

    // 建立映射关系：使 A 中的第 k 小元素与 B 中的第 k 小元素对齐
    vector<int> target(n);
    for (int k = 0; k < n; k++)
    {
        target[a[k].second] = b[k].second;
    }

    // 双重循环枚举统计 target 数组的逆序对数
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
