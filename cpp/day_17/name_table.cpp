#include <iostream>
#include <string>
#include <vector>
using namespace std;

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
    int max = 0;
    for(int i = 0; i < count; i++){
        if(max < name[i].length()){
            max = name[i].length();
        }
    }
    for (int i = 0; i <count; i++){
        cout << name[i];
        int space = max - name[i].length();
        for(int j = 0; j < space; j++){
            cout << " ";
        }
        cout << " | " << battery[i] << endl;
    }

    return 0;
}