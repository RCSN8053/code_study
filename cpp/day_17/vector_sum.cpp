#include <iostream>
#include <vector>
using namespace std;

int main() {
    vector<int> box;
    int count = 0;
    cin >> count;
    for(int i = 0; i < count; i++){
        int num = 0;
        cin >> num;
        box.push_back(num);
    }
    int total = 0;
    for(int i = 0; i< count; i++){
        total += box[i];
    }
    
    cout << "횟수: " << box.size() << endl;
    cout << "합계: " << total << endl;
    return 0;
}