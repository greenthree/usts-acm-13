#include <bits/stdc++.h>

using namespace std;

int get_step(char c)
{
    if (c == 'R')
    {
        return 0;
    }
    if (c == 'G')
    {
        return 1;
    }
    return 2;
}

int advance_to(int current, int target_mod)
{
    while (current % 3 != target_mod)
    {
        current++;
    }
    return current;
}

int main()
{
    int n;
    cin >> n;
    string s;
    cin >> s;

    vector<int> pref(n);
    pref[0] = get_step(s[0]);
    for (int i = 1; i < n; i++)
    {
        pref[i] = advance_to(pref[i - 1], get_step(s[i]));
    }

    int suf = get_step(s[n - 1]);
    int ans = max(pref[n - 1], suf);

    for (int i = n - 2; i >= 0; i--)
    {
        suf = advance_to(suf, get_step(s[i]));
        int candidate = max(pref[i], suf);
        if (candidate < ans)
        {
            ans = candidate;
        }
    }

    cout << ans << endl;

    return 0;
}
