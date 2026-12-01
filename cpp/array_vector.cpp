#include <iostream>
#include <vector>
using namespace std;

vector<int> divisor(int n);
vector<int> mk_vector_int();
double average_vector(vector<int> v);

int main() {
    
    cout << "평균 : " << average_vector(mk_vector_int()) << endl;

    // vector<int> battery;
    // int value = 0;
    // while(value != -1){
    //     cout << "배터리 입력:";
    //     cin >> value;
    //     if(value > -1){
    //         battery.push_back(value);
    //     }
    // }
    // cout << "저장한 요소 수: " << battery.size() << endl;
    // for (int i = 0; i < battery.size(); i++) {
    //     cout << "인덱스 " << i << ": " << battery[i] << endl;
    // }
    return 0;
}
vector<int> divisor(int n) {
    vector<int> nums;
    for (int i = 1; i <= n; i++) {
        if (n % i == 0) {
            nums.push_back(i);
        }
    }
    return nums;
}

double average_vector(vector<int> val){
    int total = 0;
    for(int i = 0; i < val.size(); i++){
        total += val[i];
    }
    return (double)total / val.size();
}

vector<int> mk_vector_int(){
    vector<int> vec_num;
    int num = 0;
    cout << "0이상의 수를 배열로 제작" << endl;
    while(num >= 0){
        cin >> num;
        if(num > 0){
            vec_num.push_back(num);
        }
    }
    return vec_num;
}