#include <iostream>
#include <string>
#include <vector>
using namespace std;

int main() {
    vector<string> name;
    int count = 0;
    cin >> count;
    for (int i = 0; i < count; i++) {
        string n;
        cin >> n;
        name.push_back(n);
    }
    for (int i = 0; i < name.size(); i++) {
        cout << i + 1 << "번 " << name[i] << " (" << name[i].length() << "글자)" << endl;
    }
    return 0;
}