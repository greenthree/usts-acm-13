#include <bits/stdc++.h>
using namespace std;

// 错误思路：当成无自交限制的网格行走，使用 DP 允许重复经过同一个格子
int main() {
    int n, m, k;
    if (!(cin >> n >> m >> k)) return 0;
    vector<string> g(n);
    for (int i = 0; i < n; i++) cin >> g[i];

    // dp[step][x][y]
    long long dp[20][5][5] = {0};
    dp[0][0][0] = 1;

    int dx[] = {1, -1, 0, 0};
    int dy[] = {0, 0, 1, -1};

    for (int step = 0; step < k; step++) {
        for (int x = 0; x < n; x++) {
            for (int y = 0; y < m; y++) {
                if (dp[step][x][y] == 0) continue;
                if (x == n - 1 && y == m - 1) continue; // 到终点停
                for (int dir = 0; dir < 4; dir++) {
                    int nx = x + dx[dir], ny = y + dy[dir];
                    if (nx >= 0 && nx < n && ny >= 0 && ny < m && g[nx][ny] == '.') {
                        dp[step + 1][nx][ny] += dp[step][x][y];
                    }
                }
            }
        }
    }

    cout << dp[k][n - 1][m - 1] << '\n';
    return 0;
}
