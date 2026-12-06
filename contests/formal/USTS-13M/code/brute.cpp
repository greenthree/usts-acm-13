#include <iostream>

// 朴素但绝对正确的实现槽位。实现真实暴力后，把它登记进 probhub.yaml 的
// solutions.brute，并准备能让它 TLE/MLE/OLE 的 brute-killer 数据组；
// 未登记时 judge 不会运行它。
int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    long long a, b;
    std::cin >> a >> b;
    std::cout << a + b << "\n";
    return 0;
}
