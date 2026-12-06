#include <bits/stdc++.h>
using namespace std;

int main() {
    int n, m, k;
    if (!(cin >> n >> m >> k)) return 0;
    vector<string> grid(n);
    for (int i = 0; i < n; i++) {
        cin >> grid[i];
    }

    int total_cells = n * m;
    int target = total_cells - 1;

    vector<vector<int>> adj(total_cells);
    int dr[] = {-1, 1, 0, 0};
    int dc[] = {0, 0, -1, 1};

    for (int r = 0; r < n; r++) {
        for (int c = 0; c < m; c++) {
            if (grid[r][c] == '#') continue;
            int u = r * m + c;
            for (int d = 0; d < 4; d++) {
                int nr = r + dr[d];
                int nc = c + dc[d];
                if (nr >= 0 && nr < n && nc >= 0 && nc < m && grid[nr][nc] == '.') {
                    adj[u].push_back(nr * m + nc);
                }
            }
        }
    }

    long long ans = 0;
    vector<bool> in_path(total_cells, false);

    auto dfs = [&](auto self, int u, int step) -> void {
        int r = u / m, c = u % m;
        int dist = (n - 1 - r) + (m - 1 - c);
        int rem = k - step;
        if (dist > rem || ((rem - dist) & 1)) return;
        if (u == target) {
            if (step == k) ans++;
            return;
        }
        if (step == k) return;

        for (int v : adj[u]) {
            if (!in_path[v]) {
                in_path[v] = true;
                self(self, v, step + 1);
                in_path[v] = false;
            }
        }
    };

    if (grid[0][0] == '.' && grid[n - 1][m - 1] == '.') {
        in_path[0] = true;
        dfs(dfs, 0, 0);
    }

    cout << ans << "\n";
    return 0;
}
