#include "pursuit.hpp"

#include <iomanip>
#include <iostream>
#include <string>

int main(int argc, char **argv) {
    if (argc != 3) {
        std::cerr << "usage: pursuit_cpp FORWARD_M LEFT_M\n";
        return 2;
    }
    try {
        const auto result = steering_for_point(std::stod(argv[1]), std::stod(argv[2]));
        if (!result) {
            std::cerr << "Target must be finite and forward of the vehicle.\n";
            return 2;
        }
        std::cout << std::setprecision(14) << *result << '\n';
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
