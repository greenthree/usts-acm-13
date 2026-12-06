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

    sort(weights.begin(), weights.end(), greater<int>());
    vector<int> boxes;
    for (int weight : weights)
    {
        bool placed = false;
        for (int &load : boxes)
        {
            if (load + weight <= W)
            {
                load += weight;
                placed = true;
                break;
            }
        }
        if (!placed)
        {
            boxes.push_back(weight);
        }
    }
    cout << boxes.size();
    return 0;
}
