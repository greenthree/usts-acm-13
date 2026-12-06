#include <bits/stdc++.h>
using namespace std;

int main()
{
    int n, q;
    cin >> n >> q;

    vector<long long> a(n + 1);
    for (int i = 1; i <= n; i++)
    {
        cin >> a[i];
    }

    int block_size = 60;
    int block_count = (n + block_size - 1) / block_size;

    vector<vector<long long>> blocks(block_count);
    for (int i = 1; i <= n; i++)
    {
        int bid = (i - 1) / block_size;
        blocks[bid].push_back(a[i]);
    }

    for (int bid = 0; bid < block_count; bid++)
    {
        sort(blocks[bid].begin(), blocks[bid].end());
    }

    for (int it = 0; it < q; it++)
    {
        int op;
        long long x;
        cin >> op >> x;
        if (op == 1)
        {
            a[x]++;
            int bid = (x - 1) / block_size;
            int l = bid * block_size + 1;
            int r = min(n, (bid + 1) * block_size);
            blocks[bid].clear();
            for (int j = l; j <= r; j++)
            {
                blocks[bid].push_back(a[j]);
            }
            sort(blocks[bid].begin(), blocks[bid].end());
        }
        else
        {
            int ans = 0;
            for (int bid = 0; bid < block_count; bid++)
            {
                auto it = lower_bound(blocks[bid].begin(), blocks[bid].end(), x);
                ans += (int)(blocks[bid].end() - it);
            }
            cout << ans << "\n";
        }
    }

    return 0;
}
