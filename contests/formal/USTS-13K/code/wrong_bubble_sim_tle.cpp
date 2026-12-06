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

    vector<int> target(n);
    for (int k = 0; k < n; k++)
    {
        target[a[k].second] = b[k].second;
    }

    // 错误思路：模拟每次从头扫描找到第一个相邻逆序对并进行单次交换，时间复杂度退化至 O(n * inv) = O(n^3)，在 n=5000 时必然 TLE
    long long ans = 0;
    while (true)
    {
        int found = -1;
        for (int i = 0; i < n - 1; i++)
        {
            if (target[i] > target[i + 1])
            {
                found = i;
                break;
            }
        }
        if (found == -1)
        {
            break;
        }
        swap(target[found], target[found + 1]);
        ans++;
    }

    cout << ans << endl;

    return 0;
}
