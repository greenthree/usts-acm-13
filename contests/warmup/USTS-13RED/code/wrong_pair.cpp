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
    sort(a.begin(), a.end());
    int l = 0;
    int r = n - 1;
    int count = 0;
    while (l <= r)
    {
        if (l < r && a[l] + a[r] <= W)
        {
            l++;
            r--;
        }
        else
        {
            r--;
        }
        count++;
    }
    cout << count << endl;
    return 0;
}
