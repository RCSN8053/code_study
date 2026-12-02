#include <iostream>
#include <string>
#include <vector>
using namespace std;

// 창고 로봇 배차하기
// 주문이 들어올 때마다 배터리가 가장 많은 로봇을 보낸다.
// 가장 많은 로봇도 배터리가 모자라면 "배달 불가"를 출력하고 다음 주문으로 넘어간다.
//
// 입력 예 (오른쪽 "입력" 칸에 넣는다)
// 4     <- 주문 수
// 30    <- 주문 1의 배터리 소모량
// 40    <- 주문 2의 배터리 소모량
// 25    <- 주문 3의 배터리 소모량
// 50    <- 주문 4의 배터리 소모량
//
// 기대 결과
// 주문 1: alpha 출발 (80 -> 50)
// 주문 2: charlie 출발 (60 -> 20)
// 주문 3: alpha 출발 (50 -> 25)
// 주문 4: 배달 불가
// --- 결과 ---
// alpha: 배터리 25, 배달 2회
// bravo: 배터리 45, 배달 0회
// charlie: 배터리 20, 배달 1회

// 1. Robot 구조체를 정의한다.
//    멤버: 이름(string name), 배터리(int battery), 배달 횟수(int deliveries)

struct Robot {
    string name;
    int battery;
    int deliveries;
};

// 2. 팀 전체를 출력하는 함수
//    읽기만 하므로 const 참조로 받는다.
//    출력 형식: alpha: 배터리 25, 배달 2회
//    배터리가 20 미만이면 끝에 " (충전 필요)"를 붙인다.
void print_team(const vector<Robot>& team) {
    for(int i = 0; i < team.size(); i++){
        cout << team[i].name << ": 배터리" << team[i].battery << ", 배달 " << team[i].deliveries << "회";
        if (team[i].battery < 20){
            cout << " (충전 필요)" << endl;
        }else{
            cout << endl;
        }
    }
}

// 3. 배터리가 가장 많은 로봇의 인덱스를 반환하는 함수
//    읽기만 하므로 const 참조로 받는다.
int pick_robot(const vector<Robot>& team) {
    int max_index = 0;
    for(int i = 0; i < team.size(); i++){
        if(team[i].battery > team[max_index].battery){
            max_index = i;
        }
    }return max_index;
}

// 4. 로봇 한 대를 배달 보내는 함수
//    원본을 바꿔야 하므로 참조로 받는다.
//    배터리를 cost만큼 줄이고, 배달 횟수를 1 늘린다.
void deliver(Robot& r, int cost) {
    r.battery -= cost;
    r.deliveries++;
}

int main() {
    vector<Robot> team = {
        {"alpha", 80, 0},
        {"bravo", 45, 0},
        {"charlie", 60, 0}
    };

    int n;
    cin >> n;    // 주문 수

    for (int order = 1; order <= n; order++) {
        int cost;
        cin >> cost;    // 이번 주문의 배터리 소모량

        // 5. pick_robot으로 보낼 로봇의 인덱스를 구한다.
        int robot_index = pick_robot(team);
        // 6. 그 로봇을 참조 변수로 받는다.
        //    Robot& r = team[인덱스];
        Robot& r = team[robot_index];
        // 7. r의 배터리가 cost보다 적으면 "주문 4: 배달 불가"를 출력한다.
        //    보낼 수 있으면 deliver를 호출하고
        //    "주문 1: alpha 출발 (80 -> 50)"을 출력한다.
        if(r.battery >= cost){
            cout << "주문 " << order << ": " << r.name << " 출발 (" << r.battery << " -> " << r.battery - cost << ")" << endl;
            deliver(r, cost);
        }else{
            cout << "주문 " << order << ": 배달 불가" << endl;
        }
    }

    cout << "--- 결과 ---" << endl;
    print_team(team);
    return 0;
}
