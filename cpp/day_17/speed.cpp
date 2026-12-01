#include <iostream>
using namespace std;

double speed(int m, int s){
    return double(m)/s;
}

int main() {
    cout << "속도: " << speed(100, 8) << "m/s" << endl;
    cout << "속도: " << speed(45, 6) << "m/s" << endl;
    return 0;
}