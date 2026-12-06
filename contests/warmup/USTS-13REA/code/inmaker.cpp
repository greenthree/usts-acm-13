#include "testlib.h"
#include <string>

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);

    if (argc > 1 && std::string(argv[1]) == "exact") {
        int n = std::stoi(argv[2]);
        println(n);
    } else if (argc > 1 && std::string(argv[1]) == "random") {
        int l = (argc > 2 ? std::stoi(argv[2]) : 3);
        int r = (argc > 3 ? std::stoi(argv[3]) : 13);
        println(rnd.next(l, r));
    } else {
        int l = (argc > 1 ? std::stoi(argv[1]) : 3);
        int r = (argc > 2 ? std::stoi(argv[2]) : 13);
        println(rnd.next(l, r));
    }

    return 0;
}
