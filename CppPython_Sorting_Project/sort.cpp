
#include <iostream>
#include <vector>
#include <algorithm>
#include <chrono>

using namespace std;
using namespace chrono;

int main() {
    int n, tests;

    if (!(cin >> n >> tests) || n <= 0 || tests <= 0) {
        return 1;
    }

    vector<int> original(n);

    for (int i = 0; i < n; i++) {
        if (!(cin >> original[i])) {
            return 1;
        }
    }

    vector<long long> times;
    vector<int> sortedNumbers;

    for (int test = 0; test < tests; test++) {
        // Копирование не входит в измерение
        vector<int> numbers = original;

        auto start = steady_clock::now();

        sort(numbers.begin(), numbers.end());

        auto end = steady_clock::now();

        long long elapsed =
            duration_cast<nanoseconds>(end - start).count();

        times.push_back(elapsed);

        sortedNumbers = move(numbers);
    }

    cout << "TIMES_BEGIN\n";

    for (long long t : times) {
        cout << t << "\n";
    }

    cout << "TIMES_END\n";

    cout << "DATA_BEGIN\n";

    for (int number : sortedNumbers) {
        cout << number << " ";
    }

    cout << "\nDATA_END\n";

    return 0;
}
