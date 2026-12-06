#include<bits/stdc++.h>
using namespace std;

int n, W;
int a[20];
int box[20];
int ans;

void dfs(int u, int k)
{
    if (k >= ans)
    {
        return;
    }
    if (u == n)
    {
        ans = k;
        return;
    }
    int last = -1;
    for (int i = 0; i < k; i++)
    {
        if (box[i] + a[u] <= W)
        {
            if (box[i] == last)
            {
                continue;
            }
            box[i] += a[u];
            dfs(u + 1, k);
            box[i] -= a[u];
            last = box[i];
        }
    }
    if (k + 1 < ans)
    {
        box[k] = a[u];
        dfs(u + 1, k + 1);
        box[k] = 0;
    }
}

int main()
{
    cin >> n >> W;
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
    }
    sort(a, a + n, greater<int>());
    ans = n;
    dfs(0, 0);
    cout << ans << endl;
    return 0;
}
