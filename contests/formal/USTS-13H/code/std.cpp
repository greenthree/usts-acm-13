#include <bits/stdc++.h>
using namespace std;

long long get_digit_sum(long long x)
{
    long long s = 0;
    while (x > 0)
    {
        s += x % 10;
        x /= 10;
    }
    return s;
}

int main()
{
    long long n;
    cin >> n;

    string s = to_string(n);
    while (s.size() < 9)
    {
        s = "0" + s;
    }

    vector<long long> candidates;
    candidates.push_back(n);

    for (int i = 0; i < 9; i++)
    {
        if (s[i] < '9')
        {
            string t = s;
            t[i]++;
            for (int j = i + 1; j < 9; j++)
            {
                t[j] = '0';
            }
            candidates.push_back(stoll(t));
        }
    }

    long long best_ans = candidates[0];
    long long min_sum = get_digit_sum(candidates[0]);

    for (int i = 1; i < (int)candidates.size(); i++)
    {
        long long current_val = candidates[i];
        long long current_sum = get_digit_sum(current_val);
        if (current_sum < min_sum)
        {
            min_sum = current_sum;
            best_ans = current_val;
        }
        else if (current_sum == min_sum && current_val < best_ans)
        {
            best_ans = current_val;
        }
    }

    cout << best_ans << endl;
    return 0;
}
