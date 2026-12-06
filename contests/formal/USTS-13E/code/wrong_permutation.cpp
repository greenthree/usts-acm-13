#include<bits/stdc++.h>

using namespace std;

int main()
{
    int n;
    cin >> n;

    vector<int> a(n);
    vector<pair<int, int>> sorted_a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
        sorted_a[i] = {a[i], i};
    }

    vector<int> b(n);
    for (int i = 0; i < n; i++)
    {
        cin >> b[i];
    }

    sort(sorted_a.begin(), sorted_a.end());

    vector<int> target_pos(n);
    for (int i = 0; i < n; i++)
    {
        target_pos[sorted_a[i].second] = i;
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
                curr = target_pos[curr];
            }
        }
    }

    cout << n - cycles << endl;

    return 0;
}
