#include <iostream>
using namespace std;

int main() {
    int temperature[4] = {35, 62, 48, 50};
    int total = 0;
    for (int i = 0; i < 4; i++){
        total += temperature[i];
    }
    double average = 0.0;
    average = double(total)/4;

    cout << "합계: " << total << endl;
    cout << "평균: " << average << endl;
    return 0;
}