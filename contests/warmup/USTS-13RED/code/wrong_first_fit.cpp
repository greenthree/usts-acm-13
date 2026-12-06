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
    vector<int> boxes;
    for (int i = 0; i < n; i++)
    {
        bool placed = false;
        for (int j = 0; j < (int)boxes.size(); j++)
        {
            if (boxes[j] + a[i] <= W)
            {
                boxes[j] += a[i];
                placed = true;
                break;
            }
        }
        if (!placed)
        {
            boxes.push_back(a[i]);
        }
    }
    cout << boxes.size() << endl;
    return 0;
}
