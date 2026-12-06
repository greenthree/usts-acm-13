#include "testlib.h"
#include <iostream>
#include <vector>
#include <string>
#include <algorithm>

using namespace std;

int main(int argc, char* argv[])
{
    registerGen(argc, argv, 1);

    if (argc < 2)
    {
        cerr << "Usage: inmaker <type> [args...]" << endl;
        return 1;
    }

    string type = argv[1];

    if (type == "stress")
    {
        int n = rnd.next(1, 1000);
        long long max_a = rnd.next(1LL, 1000000000LL);
        vector<long long> a(n);
        long long total = 0;
        for (int i = 0; i < n; i++)
        {
            a[i] = rnd.next(0LL, max_a);
            total += a[i];
        }
        long long S = 0;
        int opt_s = rnd.next(0, 3);
        if (opt_s == 0)
        {
            S = 0;
        }
        else if (opt_s == 1)
        {
            S = total + rnd.next(1LL, 1000000LL);
        }
        else
        {
            S = rnd.next(0LL, total);
        }
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            cout << a[i] << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "overflow")
    {
        int n = opt<int>(2);
        long long a_val = 1000000000LL;
        long long S = 100000000000000LL; // 10^14
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            cout << a_val << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "greedy_killer")
    {
        int n = opt<int>(2);
        vector<long long> a(n, 0);
        for (int i = 0; i < n - 1; i++)
        {
            a[i] = rnd.next(0, 1);
        }
        a[n - 1] = 1000000000LL;
        long long S = 500000000LL;
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            cout << a[i] << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "boundary_zero")
    {
        int n = opt<int>(2);
        long long max_a = opt<long long>(3);
        long long S = 0;
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            long long val = rnd.next(0LL, max_a);
            cout << val << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "impossible")
    {
        int n = opt<int>(2);
        long long max_a = opt<long long>(3);
        vector<long long> a(n);
        long long total = 0;
        for (int i = 0; i < n; i++)
        {
            a[i] = rnd.next(0LL, max_a);
            total += a[i];
        }
        long long S = total + rnd.next(1LL, 1000000LL);
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            cout << a[i] << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "extreme_s")
    {
        int n = opt<int>(2);
        cout << n << " " << 1000000000000000000LL << "\n";
        for (int i = 0; i < n; i++)
        {
            long long val = rnd.next(0LL, 1000000000LL);
            cout << val << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "all_same")
    {
        int n = opt<int>(2);
        long long val = opt<long long>(3);
        long long S = opt<long long>(4);
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            cout << val << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "large_max")
    {
        int n = opt<int>(2);
        vector<long long> a(n);
        long long total = 0;
        for (int i = 0; i < n; i++)
        {
            a[i] = rnd.next(0LL, 1000000000LL);
            total += a[i];
        }
        long long S = rnd.next(0LL, total);
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            cout << a[i] << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "sum_max")
    {
        int n = opt<int>(2);
        long long max_a = opt<long long>(3);
        vector<long long> a(n);
        long long total = 0;
        for (int i = 0; i < n; i++)
        {
            a[i] = rnd.next(0LL, max_a);
            total += a[i];
        }
        int idx = rnd.next(0, n - 1);
        total += (max_a - a[idx]);
        a[idx] = max_a;
        long long S = total;
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            cout << a[i] << (i + 1 < n ? " " : "\n");
        }
    }
    else if (type == "random")
    {
        int n = opt<int>(2);
        long long max_a = opt<long long>(3);
        int ratio = opt<int>(4);
        vector<long long> a(n);
        long long total = 0;
        for (int i = 0; i < n; i++)
        {
            a[i] = rnd.next(0LL, max_a);
            total += a[i];
        }
        long long S = 0;
        if (ratio == 0)
        {
            S = 0;
        }
        else if (ratio > 100)
        {
            S = total + rnd.next(1LL, 1000LL);
        }
        else
        {
            S = (long long)(total * (ratio / 100.0));
        }
        cout << n << " " << S << "\n";
        for (int i = 0; i < n; i++)
        {
            cout << a[i] << (i + 1 < n ? " " : "\n");
        }
    }
    else
    {
        cerr << "Unknown type: " << type << endl;
        return 1;
    }

    return 0;
}
