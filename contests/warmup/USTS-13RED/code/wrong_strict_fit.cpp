#include<bits/stdc++.h>
using namespace std;

int main()
{
    int n, W;
    cin >> n >> W;
    vector<int> weights(n);
    for (int i = 0; i < n; i++)
    {
        cin >> weights[i];
    }

    int states = 1 << n;
    vector<pair<int, int>> dp(states, {n + 1, 0});
    dp[0] = {0, W};
    for (int mask = 0; mask < states; mask++)
    {
        for (int i = 0; i < n; i++)
        {
            int bit = 1 << i;
            if (mask & bit)
            {
                continue;
            }

            auto [boxes, load] = dp[mask];
            // 误把恰好装满当成超重。
            if (load + weights[i] < W)
            {
                load += weights[i];
            }
            else
            {
                boxes++;
                load = weights[i];
            }
            dp[mask | bit] = min(dp[mask | bit], make_pair(boxes, load));
        }
    }
    cout << dp.back().first << endl;
    return 0;
}
