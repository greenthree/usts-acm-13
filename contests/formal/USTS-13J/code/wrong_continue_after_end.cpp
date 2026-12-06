#include <bits/stdc++.h>
using namespace std;

int n, m, k;
string g[5];
bool vis[5][5];
long long ans;
int dx[] = {1, -1, 0, 0}, dy[] = {0, 0, 1, -1};

// 错误思路：到达终点后没有停下，而是允许离开终点继续移动，并在 step == k 时再次回到终点
void dfs(int x, int y, int t) {
    if (x == n - 1 && y == m - 1 && t == k) {
        ans++;
        return;
    }
    if (t == k) return;
    for (int i = 0; i < 4; i++) {
        int a = x + dx[i], b = y + dy[i];
        if (a >= 0 && a < n && b >= 0 && b < m && g[a][b] == '.' && !vis[a][b]) {
            if (!(a == n - 1 && b == m - 1)) vis[a][b] = 1;
            dfs(a, b, t + 1);
            if (!(a == n - 1 && b == m - 1)) vis[a][b] = 0;
        }
    }
}

int main() {
    cin >> n >> m >> k;
    for (int i = 0; i < n; i++) cin >> g[i];
    vis[0][0] = 1;
    dfs(0, 0, 0);
    cout << ans << '\n';
    return 0;
}
