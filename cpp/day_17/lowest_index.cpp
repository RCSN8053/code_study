#include <iostream>
using namespace std;

int main() {
    int stock[5] = {55, 28, 72, 38, 64};
    int low = 0;
    for(int i =0;i < 5; i++){
        if(stock[i] < stock[low]){
            low = i;
        }
    }
    cout << "가장 적은 재고: " << stock[low] << endl;
    cout << "선반 인덱스: " << low << endl;
    return 0;
}