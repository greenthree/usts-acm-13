#include <iostream>
#include <vector>
using namespace std;

// 实现层错解：枚举质数乘积时 primes[i] * primes[j] 使用 32 位 int 计算，溢出为负数导致访问负下标 RE
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n, q;
    if (cin >> n >> q) {
        vector<bool> is_prime(n + 1, true);
        vector<int> primes;
        is_prime[0] = is_prime[1] = false;
        for (int i = 2; i <= n; i++) {
            if (is_prime[i]) {
                primes.push_back(i);
                for (long long j = 1LL * i * i; j <= n; j += i) {
                    is_prime[j] = false;
                }
            }
        }
        vector<int> is_semiprime(n + 1, 0);
        int P = primes.size();
        for (int i = 0; i < P; i++) {
            for (int j = i + 1; j < P; j++) {
                int prod = primes[i] * primes[j];
                if (prod <= n) {
                    is_semiprime[prod] = 1; // prod 溢出为负数时引发越界 RE
                } else {
                    break;
                }
            }
        }
        vector<int> pref(n + 1, 0);
        for (int i = 1; i <= n; i++) {
            pref[i] = pref[i - 1] + is_semiprime[i];
        }
        while (q--) {
            int l, r;
            cin >> l >> r;
            cout << pref[r] - pref[l - 1] << "\n";
        }
    }
    return 0;
}
