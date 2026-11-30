#include <iostream>
using namespace std;

int main() {
    int battery = 0;
    int distance = 0;
    cout << "배터리와 거리 입력: ";
    cin >> battery >> distance;
    cout << "배터리: " << battery << "%" << endl;
    cout << "거리: " << distance << "cm" << endl;
    return 0;
}