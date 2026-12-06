#include <cstdio>

int main() {
    int n;
    if (scanf("%d", &n) == 1) {
        int balloons = 0;
        for (int i = 1; i <= n; i++) {
            if (i > 3) {
                balloons++;
            }
        }
        printf("%d\n", balloons);
    }
    return 0;
}
