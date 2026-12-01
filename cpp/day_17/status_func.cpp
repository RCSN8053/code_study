#include <iostream>
using namespace std;

void print_status(int battery){
    if(battery >= 50){
        cout << "정상" << endl;
    }else if (battery >= 20){
        cout << "주의" << endl;
    }else{
        cout << "충전 필요" << endl;
    }
}

int main() {
    print_status(15);
    print_status(20);
    print_status(50);
    return 0;
}