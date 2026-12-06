#include "testlib.h"
#include <bits/stdc++.h>

using namespace std;

int main(int argc, char* argv[])
{
    registerGen(argc, argv, 1);

    string mode = argv[1];

    if (mode == "boundary")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        int type = opt<int>(5); // 0: on_time, 1: makeup
        println(n, m);
        for (int i = 0; i < m; i++)
        {
            if (type == 0 || n == 1)
            {
                println(1, 1);
            }
            else
            {
                println(n, 1);
            }
        }
    }
    else if (mode == "duplicate")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        println(n, m);
        int target_cnt = min(n, 10);
        for (int i = 0; i < m; i++)
        {
            int p = rnd.next(1, target_cnt);
            int d = (rnd.next(0, 1) == 0 ? p : rnd.next(p, n));
            println(d, p);
        }
    }
    else if (mode == "overwrite")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        println(n, m);
        vector<pair<int, int>> records;
        int p = rnd.next(1, min(n - 1, 100));
        records.push_back({p, p});
        int later_d = rnd.next(p + 1, n);
        records.push_back({later_d, p});

        while ((int)records.size() < m)
        {
            int cur_p = rnd.next(1, n);
            int cur_d = rnd.next(cur_p, n);
            records.push_back({cur_d, cur_p});
        }
        for (auto& r : records)
        {
            println(r.first, r.second);
        }
    }
    else if (mode == "int_div")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        int target_makeup = opt<int>(5); // 1 or 2
        println(n, m);
        vector<pair<int, int>> records;
        for (int i = 1; i <= target_makeup && i < n; i++)
        {
            records.push_back({n, i});
        }
        for (int i = target_makeup + 1; i <= n && (int)records.size() < m; i++)
        {
            records.push_back({i, i});
        }
        while ((int)records.size() < m)
        {
            int cur_p = rnd.next(target_makeup + 1, n);
            records.push_back({cur_p, cur_p});
        }
        shuffle(records.begin(), records.end());
        for (auto& r : records)
        {
            println(r.first, r.second);
        }
    }
    else if (mode == "all_on_time")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        println(n, m);
        for (int i = 0; i < m; i++)
        {
            int p = rnd.next(1, n);
            println(p, p);
        }
    }
    else if (mode == "all_makeup")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        println(n, m);
        for (int i = 0; i < m; i++)
        {
            int p = rnd.next(1, n - 1);
            int d = rnd.next(p + 1, n);
            println(d, p);
        }
    }
    else if (mode == "random")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        println(n, m);
        for (int i = 0; i < m; i++)
        {
            int p = rnd.next(1, n);
            int d = rnd.next(p, n);
            println(d, p);
        }
    }
    else if (mode == "dense")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        println(n, m);
        for (int i = 0; i < m; i++)
        {
            int p = rnd.next(1, n);
            int d = rnd.next(p, n);
            println(d, p);
        }
    }
    else if (mode == "sparse")
    {
        int n = opt<int>(3);
        int m = opt<int>(4);
        println(n, m);
        for (int i = 0; i < m; i++)
        {
            int p = rnd.next(1, n);
            int d = rnd.next(p, n);
            println(d, p);
        }
    }

    return 0;
}
