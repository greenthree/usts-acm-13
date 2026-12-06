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

    vector<bool> visited(n, false);
    int cycles = 0;
    for (int i = 0; i < n; i++)
    {
        if (!visited[i])
        {
            cycles++;
            int curr = i;
            while (!visited[curr])
            {
                visited[curr] = true;
                curr = target[curr];
            }
        }
    }

    cout << n - cycles << endl;

    return 0;
}
