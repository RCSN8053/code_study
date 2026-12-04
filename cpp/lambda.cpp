#include <iostream>
#include <string>
using namespace std;

int main() {
    auto label = [](string name) {
        return name + " 점검";
    };

    cout << label("alice") << endl;
    cout << label("bob") << endl;

    int result = [](int n) {
        return n * 2;
    }(3);

    cout << result << endl;


    return 0;
}