
#include <systemc.h>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>

extern "C" void systemc_record_cache_miss(
    uint64_t address,
    bool is_store
)
{
    static std::ofstream log("results/cache_misses.csv");
    static uint64_t miss_count = 0;

    if (miss_count == 0) {
        log << "time_ns,address,access_type\n";
    }

        log << static_cast<uint64_t>(
        sc_core::sc_time_stamp() /
        sc_core::sc_time(1, sc_core::SC_NS)
    )
        << ",0x" << std::hex << address << std::dec
        << "," << (is_store ? "write" : "read")
        << "\n";
    ++miss_count;
}
