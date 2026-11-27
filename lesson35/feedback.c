#include <assert.h>
#include <stdint.h>
#include <stdio.h>

static int32_t tick_delta(uint16_t previous, uint16_t current) {
    const uint16_t modular = (uint16_t)(current - previous);
    return modular < 32768u ? (int32_t)modular : (int32_t)modular - 65536;
}

static double speed_m_s(int32_t delta, double radius_m, double ticks_per_turn, double dt_s) {
    assert(radius_m > 0.0 && ticks_per_turn > 0.0 && dt_s > 0.0);
    const double two_pi = 6.283185307179586;
    return (double)delta * two_pi * radius_m / (ticks_per_turn * dt_s);
}

int main(void) {
    assert(tick_delta(65532, 7) == 11);
    assert(tick_delta(7, 65532) == -11);
    assert(tick_delta(12345, 12345) == 0);
    printf("Wrap-safe measured speed: %.4f m/s\n", speed_m_s(11, 0.044, 2048, 0.02));
    return 0;
}
