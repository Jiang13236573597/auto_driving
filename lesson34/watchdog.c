/* C11 controller-side reference. Drive output is represented as data. */
#include <assert.h>
#include <math.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

typedef struct {
    double speed_m_s;
    double steering_rad;
} Drive;

typedef struct {
    bool armed;
    bool emergency;
    bool have_packet;
    uint32_t last_ms;
    Drive command;
} Watchdog;

static const Drive stopped = {0.0, 0.0};
static const uint32_t timeout_ms = 200;

static void disarm(Watchdog *state) {
    state->armed = false;
    state->have_packet = false;
    state->command = stopped;
}

static bool arm(Watchdog *state) {
    if (state->emergency) {
        return false;
    }
    disarm(state);
    state->armed = true;
    return true;
}

static void set_emergency(Watchdog *state, bool pressed) {
    state->emergency = pressed;
    if (pressed) {
        disarm(state);
    }
}

static bool accept(Watchdog *state, uint32_t now_ms, Drive command) {
    if (!state->armed) {
        return false;
    }
    const uint32_t elapsed_ms = now_ms - state->last_ms;
    if (!isfinite(command.speed_m_s) || !isfinite(command.steering_rad) ||
        command.speed_m_s < 0.0 || command.speed_m_s > 0.20 ||
        fabs(command.steering_rad) > 0.45 ||
        (state->have_packet && elapsed_ms > timeout_ms)) {
        disarm(state);
        return false;
    }
    state->last_ms = now_ms;
    state->have_packet = true;
    state->command = command;
    return true;
}

static Drive tick(Watchdog *state, uint32_t now_ms) {
    if (!state->armed || !state->have_packet) {
        return stopped;
    }
    if (now_ms - state->last_ms > timeout_ms) {
        disarm(state);
    }
    return state->command;
}

int main(void) {
    Watchdog state = {0};
    const Drive forward = {0.12, 0.10};
    assert(tick(&state, 0).speed_m_s == 0);
    assert(!accept(&state, 0, forward));
    assert(arm(&state));
    assert(accept(&state, UINT32_MAX - 15u, forward));
    assert(tick(&state, 30u).speed_m_s == forward.speed_m_s);
    assert(tick(&state, 300u).speed_m_s == 0);
    assert(!accept(&state, 305u, forward));
    assert(arm(&state) && accept(&state, 310u, forward));
    set_emergency(&state, true);
    assert(!arm(&state) && tick(&state, 315u).speed_m_s == 0);
    set_emergency(&state, false);
    assert(!accept(&state, 320u, forward));
    puts("C watchdog timeout, clock wrap and emergency latching checked.");
}
