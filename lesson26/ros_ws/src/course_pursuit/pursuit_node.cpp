#include "pursuit.hpp"

#include <memory>

#include <geometry_msgs/msg/point_stamped.hpp>
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/float64.hpp>

class PursuitNode final : public rclcpp::Node {
public:
    PursuitNode() : Node("course_cpp_pursuit") {
        output_ = create_publisher<std_msgs::msg::Float64>("/course/steering_example", 1);
        subscription_ = create_subscription<geometry_msgs::msg::PointStamped>(
            "/course/lookahead_point", 1,
            [this](geometry_msgs::msg::PointStamped::ConstSharedPtr message) {
                const auto age = (get_clock()->now() -
                    rclcpp::Time(message->header.stamp, get_clock()->get_clock_type())).seconds();
                if (message->header.frame_id != "base_link" || age < 0.0 || age > 1.0) {
                    RCLCPP_WARN(get_logger(), "Expected a recent target in base_link.");
                    return;
                }
                const auto angle = steering_for_point(message->point.x, message->point.y);
                if (angle) {
                    std_msgs::msg::Float64 result;
                    result.data = *angle;
                    output_->publish(result);
                }
            });
    }

private:
    rclcpp::Publisher<std_msgs::msg::Float64>::SharedPtr output_;
    rclcpp::Subscription<geometry_msgs::msg::PointStamped>::SharedPtr subscription_;
};

int main(int argc, char **argv) {
    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<PursuitNode>());
    rclcpp::shutdown();
}
