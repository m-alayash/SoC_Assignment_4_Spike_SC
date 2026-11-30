#include <systemc.h>
#include <iostream>

extern int spike_main(int argc, char** argv);

void register_systemc_clock(const sc_core::sc_event& event);

SC_MODULE(SpikeRunner)
{
    sc_core::sc_clock clk;
    int argc;
    char** argv;

    void run()
    {
        std::cout << "Starting Spike under SystemC control\n";

        int result = spike_main(argc, argv);

        std::cout << "Spike exited with code "
                  << result << '\n';

        sc_core::sc_stop();
    }

    SC_HAS_PROCESS(SpikeRunner);

    SpikeRunner(sc_core::sc_module_name name, int ac, char** av)
        : sc_core::sc_module(name),
          clk("clk", sc_core::sc_time(1, sc_core::SC_NS)),
          argc(ac),
          argv(av)
    {
        register_systemc_clock(clk.posedge_event());
        SC_THREAD(run);
    }
};

int sc_main(int argc, char* argv[])
{
    SpikeRunner runner("spike_runner", argc, argv);

    sc_core::sc_start();

    return 0;
}
