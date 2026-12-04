#include <iostream>
#include <string>
using namespace std;

class Robot{
private:
    string name;
    int battery;
    int deliveries;

    bool outOfRangebattery(int battery){
        if (battery > 100 || battery < 0){
            return true;
        }return false;
    }

public:
    Robot(){
        name = "미지정";
        battery = 100;
        deliveries = 0;
    }
    Robot (string robot_name, int start_battery){
        name = robot_name;
        if (outOfRangebattery(start_battery)){
            battery = 100;
        }else{
            battery = start_battery;
        }
        deliveries = 0;
        cout << "로봇이 만들어졌습니다." << endl;
        cout << "이름 : " << name << endl;
        cout << "배터리 : " << battery << endl;
        cout << "배달 횟수 : " << deliveries << endl;
    }
    ~Robot() {
        cout << "회수: " << name << endl;
    }
    void rename(string name){
       this -> name = name;
    //    (*this).name = name;
    }
    string get_name() const{
        return name;
    }
};

int main(){
    Robot r("ASD", 80);
    r.rename("QWE");
    cout << r.get_name() << endl;
    return 0; 
}