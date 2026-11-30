// #include <iostream>
// using namespace std;

// int main() {
//     int rows = 0;
//     int cols = 0;
//     int visit = 0;
//     cin >> rows >> cols >> visit;

//     int cnt = 0;
//     int cnt_rows = 0;
//     int cnt_cols = 1;
//     for(int i = 1; i < rows; i++){
//         cnt_rows = i;
//         if (i%2 == 1){
//             for(int col = 0; col < cols; col++){
//                 if(visit>cnt){
//                     cnt++;
//                     cnt_cols++;
//                     cout << "!" << cnt_cols << endl;
//                 }
//             }
//         }else{
//             for(int col = cols; 0 < col; col--){
//                 if(visit>cnt){
//                     cnt++;
//                     cnt_cols--;
//                     cout << "@" << cnt_cols << endl;
//                 }
//             }
//         }
//     }
//     cout << cnt_rows << " " << cnt_cols << endl;
//     return 0;
// }
