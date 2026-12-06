#include<bits/stdc++.h>

using namespace std;

struct FenwickTree
{
    int size;
    vector<long long> tree;

    FenwickTree(int n)
    {
        size = n;
        tree.assign(n + 1, 0);
    }

    void add(int i, long long delta)
    {
        for (; i <= size; i += i & -i)
        {
            tree[i] += delta;
        }
    }

    long long query(int i)
    {
        long long sum = 0;
        for (; i > 0; i -= i & -i)
        {
            sum += tree[i];
        }
        return sum;
    }
};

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
        // 1-based indexing for Fenwick Tree
        target[a[k].second] = b[k].second + 1;
    }

    FenwickTree bit(n);
    long long ans = 0;
    for (int i = 0; i < n; i++)
    {
        ans += (i - bit.query(target[i]));
        bit.add(target[i], 1);
    }

    cout << ans << endl;

    return 0;
}
