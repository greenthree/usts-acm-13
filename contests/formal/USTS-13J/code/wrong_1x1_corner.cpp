#include <bits/stdc++.h>
using namespace std;

int n, m, k;
string g[5];
bool vis[5][5];
long long ans;
int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};

void dfs(int x, int y, int t) {
    int d = n - 1 - x + m - 1 - y, rem = k - t;
    if (d > rem || (rem - d) % 2)
        return;
    if (x == n - 1 && y == m - 1) {
        ans += (t == k);
        return;
    }
    if (t == k)
        return;
    for (int i = 0; i < 4; i++) {
        int a = x + dx[i], b = y + dy[i];
        if (a >= 0 && a < n && b >= 0 && b < m && g[a][b] == '.' && !vis[a][b]) {
            vis[a][b] = 1;
            dfs(a, b, t + 1);
            vis[a][b] = 0;
        }
    }
}

int main() {
    cin >> n >> m >> k;
    for (int i = 0; i < n; i++) cin >> g[i];
    // 错误特判：误认为只要 n==1 && m==1，答案就总是 1（无论 k 是否为 0）
    if (n == 1 && m == 1) {
        cout << 1 << '\n';
        return 0;
    }
    vis[0][0] = 1;
    dfs(0, 0, 0);
    cout << ans << '\n';
    return 0;
}
