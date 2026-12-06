#include "testlib.h"
#include <vector>
#include <algorithm>
#include <set>
#include <string>

using namespace std;

const int MINV = -1000000;
const int MAXV = 1000000;

vector<int> gen_distinct(int n, int min_val, int max_val)
{
    set<int> st;
    vector<int> res;
    res.reserve(n);
    while ((int)st.size() < n)
    {
        int val = rnd.next(min_val, max_val);
        if (st.insert(val).second)
        {
            res.push_back(val);
        }
    }
    return res;
}

void print_case(const vector<int>& a, const vector<int>& b)
{
    int n = a.size();
    println(n);
    for (int i = 0; i < n; i++)
    {
        if (i > 0)
        {
            printf(" ");
        }
        printf("%d", a[i]);
    }
    printf("\n");
    for (int i = 0; i < n; i++)
    {
        if (i > 0)
        {
            printf(" ");
        }
        printf("%d", b[i]);
    }
    printf("\n");
}

int main(int argc, char* argv[])
{
    registerGen(argc, argv, 1);

    string mode = argv[1];

    if (mode == "random")
    {
        int n = atoi(argv[2]);
        vector<int> a = gen_distinct(n, MINV, MAXV);
        vector<int> b = gen_distinct(n, MINV, MAXV);
        print_case(a, b);
    }
    else if (mode == "same_order")
    {
        int n = atoi(argv[2]);
        vector<int> a = gen_distinct(n, MINV, MAXV);
        vector<int> b = gen_distinct(n, MINV, MAXV);
        sort(a.begin(), a.end());
        sort(b.begin(), b.end());
        // Shuffle positions simultaneously so their relative rank at each position is identical
        vector<int> p(n);
        for (int i = 0; i < n; i++)
        {
            p[i] = i;
        }
        shuffle(p.begin(), p.end());
        vector<int> shuf_a(n), shuf_b(n);
        for (int i = 0; i < n; i++)
        {
            shuf_a[i] = a[p[i]];
            shuf_b[i] = b[p[i]];
        }
        print_case(shuf_a, shuf_b);
    }
    else if (mode == "opposite_order")
    {
        int n = atoi(argv[2]);
        vector<int> a = gen_distinct(n, MINV, MAXV);
        vector<int> b = gen_distinct(n, MINV, MAXV);
        sort(a.begin(), a.end());
        sort(b.begin(), b.end(), greater<int>());
        // Permutation killer: A is asc, B is desc, so inversions between them is n*(n-1)/2
        print_case(a, b);
    }
    else if (mode == "nearly_same")
    {
        int n = atoi(argv[2]);
        int swaps = atoi(argv[3]);
        vector<int> a = gen_distinct(n, MINV, MAXV);
        vector<int> b = gen_distinct(n, MINV, MAXV);
        sort(a.begin(), a.end());
        sort(b.begin(), b.end());
        vector<int> p(n);
        for (int i = 0; i < n; i++)
        {
            p[i] = i;
        }
        shuffle(p.begin(), p.end());
        vector<int> shuf_a(n), shuf_b(n);
        for (int i = 0; i < n; i++)
        {
            shuf_a[i] = a[p[i]];
            shuf_b[i] = b[p[i]];
        }
        for (int k = 0; k < swaps; k++)
        {
            int idx = rnd.next(0, n - 2);
            swap(shuf_a[idx], shuf_a[idx + 1]);
        }
        print_case(shuf_a, shuf_b);
    }
    else if (mode == "extreme")
    {
        string sub = argv[2];
        if (sub == "min_1")
        {
            vector<int> a = {rnd.next(MINV, MAXV)};
            vector<int> b = {rnd.next(MINV, MAXV)};
            print_case(a, b);
        }
        else if (sub == "min_2_same")
        {
            vector<int> a = gen_distinct(2, MINV, MAXV);
            sort(a.begin(), a.end());
            vector<int> b = gen_distinct(2, MINV, MAXV);
            sort(b.begin(), b.end());
            print_case(a, b);
        }
        else if (sub == "min_2_oppo")
        {
            vector<int> a = gen_distinct(2, MINV, MAXV);
            sort(a.begin(), a.end());
            vector<int> b = gen_distinct(2, MINV, MAXV);
            sort(b.begin(), b.end(), greater<int>());
            print_case(a, b);
        }
        else if (sub == "bound_val")
        {
            int n = 10;
            vector<int> a = gen_distinct(n, -100, 100);
            a[0] = MINV;
            a[n - 1] = MAXV;
            shuffle(a.begin(), a.end());
            vector<int> b = gen_distinct(n, -100, 100);
            b[0] = MINV;
            b[n - 1] = MAXV;
            shuffle(b.begin(), b.end());
            print_case(a, b);
        }
    }

    return 0;
}
