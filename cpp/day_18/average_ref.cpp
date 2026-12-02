#include <iostream>
#include <vector>
using namespace std;

double average(vector<int> val);

int main() {
    vector<int> temperature;
    int count = 0;
    cout << "개수 입력: ";
    cin >> count;
    cout << "값 입력: ";
    for (int i = 0; i < count; i++) {
        int value = 0;
        cin >> value;
        temperature.push_back(value);
    }
    cout << "평균: " << average(temperature) << endl;
    return 0;
}

double average(vector<int> val){
    int sum = 0;
    for(int i = 0; i < val.size(); i++){
        sum += val[i];
    }
    return double(sum)/val.size();
}