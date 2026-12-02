#include <iostream>
using namespace std;

void use(int* battery) {
    if (battery == nullptr) {
        cout << "사용할 로봇이 없다" << endl;
        return;
    }
    *battery -= 5;
}

int main() {
    int battery = 100;
    use(&battery);
    use(&battery);
    use(nullptr);
    cout << "남은 배터리: " << battery << endl;
    return 0;
}