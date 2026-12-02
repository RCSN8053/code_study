#include <iostream>
using namespace std;

/*
[요구사항 1] takeDamage(int* hp, int damage)
- hp가 nullptr이면 아무 동작도 하지 않고 리턴합니다.
- 원본 hp를 damage만큼 감소시키되, 0 미만이면 0으로 맞춥니다.

[요구사항 2] spendGold(int* gold, int price)
- gold가 nullptr이거나 *gold가 price보다 작으면 골드를 수정하지 않고 false를 반환합니다.
- 충분하면 *gold에서 price만큼 차감하고 true를 반환합니다.
*/

void takeDamage(int* hp, int damage);
bool spendGold(int* gold, int price);

int main() {
    int hp = 50;
    int gold = 100;

    takeDamage(&hp, 20);
    bool paid1 = spendGold(&gold, 40);
    bool paid2 = spendGold(&gold, 80);

    cout << "HP: " << hp << ", GOLD: " << gold
         << ", paid1: " << paid1 << ", paid2: " << paid2 << endl;
    return 0;
}

// void charge(int* battery) {
//     *battery += 10;
//     cout << "함수 안: " << *battery << endl;
// }

// void ptr_null(int* a){
//     if(a == nullptr){
//         cout << a << "is Null" << endl;
//         return;
//     }
// }

void takeDamage(int* hp, int damage) {
    if(hp == nullptr){
        return;
    }
    *hp -= damage;
    if(*hp < 0){
        *hp = 0;
    }
}

bool spendGold(int* gold, int price) {
    if(gold != nullptr){
        if(*gold >= price){
            *gold -= price;
            return true;
        }else{
            return false;
        }
    }
}
