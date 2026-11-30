
#ifndef SYSTEMC_BRIDGE_H
#define SYSTEMC_BRIDGE_H

#include <systemc.h>

// Called from SPIKE's instruction-execution loop
// Implemented by my SystemC integration
extern "C" void systemc_wait_for_clock();

#endif
