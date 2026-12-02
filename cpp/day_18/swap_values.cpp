#include <iostream>
using namespace std;

void swap_values(int* a, int* b);

int main() {
    int a = 0;
    int b = 0;
    cout << "두 값 입력: ";
    cin >> a >> b;
    swap_values(&a, &b);
    cout << "바꾼 뒤: " << a << " " << b << endl;
    return 0;
}

void swap_values (int* a, int* b){
    int c = *a;
    *a = *b;
    *b = c;
}