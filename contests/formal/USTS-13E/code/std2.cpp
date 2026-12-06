#include<bits/stdc++.h>

using namespace std;

long long merge_and_count(vector<int>& arr, vector<int>& temp, int left, int mid, int right)
{
    int i = left;
    int j = mid + 1;
    int k = left;
    long long inv_count = 0;

    while (i <= mid && j <= right)
    {
        if (arr[i] <= arr[j])
        {
            temp[k++] = arr[i++];
        }
        else
        {
            temp[k++] = arr[j++];
            inv_count += (mid - i + 1);
        }
    }

    while (i <= mid)
    {
        temp[k++] = arr[i++];
    }

    while (j <= right)
    {
        temp[k++] = arr[j++];
    }

    for (int p = left; p <= right; p++)
    {
        arr[p] = temp[p];
    }

    return inv_count;
}

long long merge_sort_count(vector<int>& arr, vector<int>& temp, int left, int right)
{
    long long inv_count = 0;
    if (left < right)
    {
        int mid = left + (right - left) / 2;
        inv_count += merge_sort_count(arr, temp, left, mid);
        inv_count += merge_sort_count(arr, temp, mid + 1, right);
        inv_count += merge_and_count(arr, temp, left, mid, right);
    }
    return inv_count;
}

int main()
{
    int n;
    cin >> n;

    vector<int> a(n);
    for (int i = 0; i < n; i++)
    {
        cin >> a[i];
    }

    vector<int> b(n);
    for (int i = 0; i < n; i++)
    {
        cin >> b[i];
    }

    vector<int> temp(n);
    long long ans = merge_sort_count(a, temp, 0, n - 1);

    cout << ans << endl;

    return 0;
}
