#ifndef COURSE_PURSUIT_HPP
#define COURSE_PURSUIT_HPP

#include <algorithm>
#include <cmath>
#include <optional>

inline std::optional<double> steering_for_point(double forward, double left,
                                                double wheelbase = 0.32,
                                                double max_steering = 0.5) {
    const double distance_squared = forward * forward + left * left;
    if (!std::isfinite(distance_squared) || forward <= 0.0 || distance_squared < 1e-8) {
        return std::nullopt;
    }
    const double angle = std::atan(wheelbase * 2.0 * left / distance_squared);
    return std::clamp(angle, -max_steering, max_steering);
}

#endif
