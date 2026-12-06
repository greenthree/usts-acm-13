#include <iostream>

using namespace std;

int main() {
    int n;
    cin >> n;
    // 错误理解：偏移差 1，误扣除了 2 题
    cout << n - 2 << endl;
    return 0;
}
