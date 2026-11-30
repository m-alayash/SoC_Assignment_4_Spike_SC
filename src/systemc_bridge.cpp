#include <systemc.h>
#include <iostream>

// Set by the SystemC runner before Spike starts
static const sc_core::sc_event* clock_event = nullptr;

void register_systemc_clock(const sc_core::sc_event& event)
{
    clock_event = &event;
}

extern "C" void systemc_wait_for_clock()
{
    if (!clock_event) {
        SC_REPORT_FATAL("SpikeBridge", "SystemC clock not registered");
    }

    static uint64_t step_count = 0;

    sc_core::wait(*clock_event);

    ++step_count;

    if (step_count <= 5) {
        std::cout << "[SystemC] Step "
                  << step_count
                  << " at "
                  << sc_core::sc_time_stamp()
                  << std::endl;
    }
}

