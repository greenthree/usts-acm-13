#include<bits/stdc++.h>
using namespace std;

int n, W, answer;
int weights[16], loads[16];

void search(int item, int used)
{
    if (item == n)
    {
        answer = min(answer, used);
        return;
    }

    for (int i = 0; i < used; i++)
    {
        if (loads[i] + weights[item] <= W)
        {
            loads[i] += weights[item];
            search(item + 1, used);
            loads[i] -= weights[item];
        }
    }

    // 直接枚举所有可行分组，不按当前最优解剪枝。
    loads[used] = weights[item];
    search(item + 1, used + 1);
}

int main()
{
    cin >> n >> W;
    for (int i = 0; i < n; i++)
    {
        cin >> weights[i];
    }
    answer = n;
    search(0, 0);
    cout << answer << endl;
    return 0;
}
