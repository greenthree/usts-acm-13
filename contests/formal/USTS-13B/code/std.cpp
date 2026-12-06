#include <bits/stdc++.h>

using namespace std;

int main()
{
    long long a, b, c;
    if (cin >> a >> b >> c)
    {
        long long arr[3] = {a, b, c};
        sort(arr, arr + 3);
        cout << arr[1] << endl;
    }
    return 0;
}
