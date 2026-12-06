#include "testlib.h"
#include <vector>
#include <algorithm>
#include <string>

using namespace std;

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

vector<int> gen_sorted_b(int n)
{
    vector<int> b(n);
    for (int i = 0; i < n; i++)
    {
        b[i] = i + 1;
    }
    return b;
}

int main(int argc, char* argv[])
{
    registerGen(argc, argv, 1);

    string mode = argv[1];

    if (mode == "hack_321")
    {
        vector<int> a = {3, 2, 1};
        vector<int> b = {1, 2, 3};
        print_case(a, b);
    }
    else if (mode == "hack_312")
    {
        vector<int> a = {3, 1, 2};
        vector<int> b = {1, 2, 3};
        print_case(a, b);
    }
    else if (mode == "random")
    {
        int n = atoi(argv[2]);
        vector<int> a = rnd.perm(n, 1);
        vector<int> b = gen_sorted_b(n);
        print_case(a, b);
    }
    else if (mode == "sorted")
    {
        int n = atoi(argv[2]);
        vector<int> a = gen_sorted_b(n);
        vector<int> b = gen_sorted_b(n);
        print_case(a, b);
    }
    else if (mode == "reversed")
    {
        int n = atoi(argv[2]);
        vector<int> a(n);
        for (int i = 0; i < n; i++)
        {
            a[i] = n - i;
        }
        vector<int> b = gen_sorted_b(n);
        print_case(a, b);
    }
    else if (mode == "perm_killer")
    {
        int n = atoi(argv[2]);
        vector<int> a(n);
        for (int i = 0; i < n; i++)
        {
            a[i] = n - i;
        }
        vector<int> b = gen_sorted_b(n);
        print_case(a, b);
    }
    else if (mode == "desc_killer")
    {
        int n = atoi(argv[2]);
        vector<int> a = gen_sorted_b(n);
        vector<int> b = gen_sorted_b(n);
        print_case(a, b);
    }
    else if (mode == "nearly_sorted")
    {
        int n = atoi(argv[2]);
        int swaps = atoi(argv[3]);
        vector<int> a = gen_sorted_b(n);
        for (int k = 0; k < swaps; k++)
        {
            int idx = rnd.next(0, n - 2);
            swap(a[idx], a[idx + 1]);
        }
        vector<int> b = gen_sorted_b(n);
        print_case(a, b);
    }
    else if (mode == "extreme")
    {
        string sub = argv[2];
        if (sub == "min_1")
        {
            vector<int> a = {1};
            vector<int> b = {1};
            print_case(a, b);
        }
        else if (sub == "min_2_sorted")
        {
            vector<int> a = {1, 2};
            vector<int> b = {1, 2};
            print_case(a, b);
        }
        else if (sub == "min_2_rev")
        {
            vector<int> a = {2, 1};
            vector<int> b = {1, 2};
            print_case(a, b);
        }
    }

    return 0;
}
