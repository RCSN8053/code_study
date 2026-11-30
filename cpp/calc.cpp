#include <iostream>
using namespace std;

int main() {
    int seconds = 0;
    cout << "초 입력: ";
    cin >> seconds;

    int minutes = seconds / 60;
    int remain = seconds % 60;
    cout << minutes << "분 " << remain << "초" << endl;
    return 0;
}