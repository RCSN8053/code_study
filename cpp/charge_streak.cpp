/*
1~100을 입력 받고 n 개만큼의 유효값을 받는다.
유효값은 0미만이지 않고 100초과하지 않는다.
무효값을 받을때마다 재입력 횟수를 늘리고 재입력 받는다.
유효값을 번호 순서로 보았을때 20미만의 수가 연속으로 이어진 수를 센다.(1부터)
끝나면 길이이와 재입력 횟수를 출력한다.
배열 사용 X
*/

#include <iostream>
using namespace std;

int main(){
    int robot = 0;
    while (robot == 0){
        cout << "로봇 수를 입력하시오 (1~100) : ";
        cin >> robot;
        if(robot < 0){
            robot = 0;
        }if(robot > 100){
            robot = 0;
        }
    }
    int retries = 0;
    int len = 0;
    int len_best = 0;
    int best_start = 0;
    for(int i = 1; i <= robot; i++){
        int battery = 0;
        cin >> battery;
        while (battery < 0 || battery > 100){
            cout << battery << "는 유효하지 않습니다. (1 ~ 100로 입력해주세요.)" << endl;
            cin >> battery;
            retries++;
        }

        if (battery < 20){
            // cout << "/len!" << len;
            len++;
            // cout << "/len@" << len;
            if (len==1){
                // cout << "/best_start!" << best_start;
            }
        }else{
            if (len_best < len){
                // cout << "/len#" << len;
                len_best = len;
                best_start = i-len;
                // cout << "/len_best!" << len_best;
            }
            len = 0;
        }
    }
    if (len_best < len){
        len_best = len;
    }
    cout << "재입력 횟수 : " << retries << endl;
    if (len_best == 0){
        cout << "최장 구간: 없음" << endl;
    }else{
        cout << "최장 구간: " << best_start << "~" << best_start + len_best -1 << "(" << len_best << "대)" << endl;
    }
    return 0;
    
}