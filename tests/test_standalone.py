"""Optional end-to-end check of the direct ORFS netlist + STA path."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


@unittest.skipUnless(os.getenv("RTL_ORFS_E2E") == "1", "requires ORFS and Nangate45")
class StandaloneTests(unittest.TestCase):
    def test_synthesis_without_evaluator(self):
        flow = Path(os.environ["ORFS_ROOT"]).resolve() / "flow"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            env = os.environ.copy()
            env["PATH"] = os.pathsep.join(
                d for d in env["PATH"].split(os.pathsep)
                if d and not (Path(d) / "rtl-eval").exists())
            self.assertIsNone(shutil.which("rtl-eval", path=env["PATH"]))

            def run(*args):
                proc = subprocess.run(args, cwd=root, env=env, text=True, timeout=180,
                                      stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                self.assertEqual(proc.returncode, 0, proc.stdout[-4000:])
                return proc.stdout

            rtl = root / "counter.sv"
            rtl.write_text("""module counter(input logic clk, rst, en, output logic [7:0] q);
  always_ff @(posedge clk)
    if (rst) q <= 8'b0;
    else if (en) q <= q + 8'd1;
endmodule
""")
            sdc = root / "timing.sdc"
            sdc.write_text("""create_clock -name core -period 2.0 [get_ports clk]
set_input_delay 0.2 -clock core [get_ports {en rst}]
set_output_delay 0.2 -clock core [all_outputs]
set_input_transition 0.03 [get_ports {en rst}]
set_load 5.0 [all_outputs]
""")
            cfg = root / "config.mk"
            cfg.write_text(f"""export DESIGN_NAME = counter
export PLATFORM = nangate45
export VERILOG_FILES = {rtl}
export SDC_FILE = {sdc}
""")
            lint = run("verilator", "--lint-only", "--sv", "-Wall", "--top-module", "counter", rtl)
            self.assertNotIn("%Warning", lint)
            net = root / "results/nangate45/counter/guard/1_2_yosys.v"
            run("make", "-C", flow, f"DESIGN_CONFIG={cfg}", f"WORK_HOME={root}",
                "FLOW_VARIANT=guard", "NUM_CORES=1", net)
            self.assertGreater(net.stat().st_size, 0)
            self.assertFalse(net.with_name("1_synth.odb").exists())
            script = root / "post.tcl"
            env.update(NET=str(net), CONSTRAINTS=str(sdc),
                       LIB=str(flow / "platforms/nangate45/lib/NangateOpenCellLibrary_typical.lib"))
            script.write_text("""read_liberty $::env(LIB)
read_verilog $::env(NET)
link_design counter
read_sdc $::env(CONSTRAINTS)
check_setup -verbose
report_checks -path_delay min_max
report_worst_slack -max
report_worst_slack -min
report_tns
exit
""")
            log = run(env.get("OPENSTA_EXE", "sta"), "-no_init", "-exit", script)
            self.assertNotRegex(log, r"(?im)^\s*(?:warning|error)\b")
            for label in ("worst slack max", "worst slack min", "tns max"):
                self.assertRegex(log, rf"{label}\s+-?\d+\.\d+")
