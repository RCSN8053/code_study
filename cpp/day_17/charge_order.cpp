#include <iostream>
#include <string>
#include <vector>
using namespace std;

int lowest_index(vector<int> v) {
    int low = 0;
    for (int i = 0; i < v.size(); i++) {
        if (v[i] < v[low]) {
            low = i;
        }
    }
    return low;
}

int main() {
    vector<string> name;
    vector<int> battery;
    int count = 0;
    cin >> count;
    for (int i = 0; i < count; i++) {
        string n;
        int b = 0;
        cin >> n >> b;
        name.push_back(n);
        battery.push_back(b);
    }

    for(int i = 0; i < count; i++){
        int low = lowest_index(battery);
        cout <<  i << ". " << name[low] << " " << battery[low] << endl;
        battery[low] = 101;
    }
    return 0;
}