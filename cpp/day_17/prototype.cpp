#include <iostream>
using namespace std;

int remain_minutes(int battery) ;

int main() {
    cout << "남은 시간: " << remain_minutes(40) << "분" << endl;
    return 0;
}

int remain_minutes(int battery) {
    return battery * 3;
}