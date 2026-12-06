#include<bits/stdc++.h>
using namespace std;

int main()
{
    int n, W;
    cin >> n >> W;
    vector<int> a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
    }

    int limit = 1 << n;
    // dp[mask] = {箱子数, 最后一个箱子的当前重量}
    vector<pair<int, int>> dp(limit, {1e9, 1e9});
    dp[0] = {1, 0};

    for (int mask = 0; mask < limit; mask++)
    {
        if (dp[mask].first == 1e9)
        {
            continue;
        }
        int cur_boxes = dp[mask].first;
        int cur_w = dp[mask].second;

        for (int i = 0; i < n; i++)
        {
            if (!(mask & (1 << i)))
            {
                int next_mask = mask | (1 << i);
                pair<int, int> cand;
                if (cur_w + a[i] <= W)
                {
                    cand = {cur_boxes, cur_w + a[i]};
                }
                else
                {
                    cand = {cur_boxes + 1, a[i]};
                }
                if (cand < dp[next_mask])
                {
                    dp[next_mask] = cand;
                }
            }
        }
    }

    cout << dp[limit - 1].first << endl;
    return 0;
}
