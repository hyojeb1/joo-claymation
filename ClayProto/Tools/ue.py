"""Run Python inside the running ClayProto Unreal Editor via Python Remote Execution.

Usage:
  python ue.py <script.py> [args...]   # execute a file in the editor
  python ue.py -c "<statement>"        # execute a statement in the editor
"""
import os
import sys
import tempfile
import time

sys.path.insert(0, r"C:\Program Files\Epic Games\UE_5.8\Engine\Plugins\Experimental\PythonScriptPlugin\Content\Python")
import remote_execution as rex

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    if sys.argv[1] == "-c":
        command, mode = sys.argv[2], rex.MODE_EXEC_STATEMENT
    else:
        sys.argv[1] = os.path.abspath(sys.argv[1])
        wrapper = os.path.join(tempfile.gettempdir(), "ue_runpy_wrapper.py")
        with open(wrapper, "w", encoding="utf-8") as f:
            f.write(
                "import sys as _s, runpy as _r, gc as _g\n"
                f"_s.argv = {sys.argv[1:]!r}\n"
                f"if {TOOLS_DIR!r} not in _s.path:\n"
                f"    _s.path.insert(0, {TOOLS_DIR!r})\n"
                "for _m in [k for k in _s.modules if k == 'claylab' or k.startswith('claylab.')]:\n"
                "    del _s.modules[_m]\n"
                "try:\n"
                f"    _r.run_path({sys.argv[1]!r}, run_name='__main__')\n"
                "finally:\n"
                "    _g.collect()\n"
            )
        command, mode = wrapper, rex.MODE_EXEC_FILE

    cfg = rex.RemoteExecutionConfig()
    cfg.multicast_bind_address = "127.0.0.1"
    remote = rex.RemoteExecution(cfg)
    remote.start()
    try:
        deadline = time.time() + 15
        while not remote.remote_nodes and time.time() < deadline:
            time.sleep(0.2)
        if not remote.remote_nodes:
            print("ERROR: no Unreal Editor found (is it running with remote execution enabled?)")
            return 3
        remote.open_command_connection(remote.remote_nodes[0]["node_id"])
        result = remote.run_command(command, unattended=True, exec_mode=mode)
        for entry in result.get("output", []):
            print(f"[{entry['type']}] {entry['output']}".rstrip())
        if result.get("result") not in (None, "None", ""):
            print("RESULT:", result["result"])
        return 0 if result.get("success") else 1
    finally:
        remote.stop()


if __name__ == "__main__":
    sys.exit(main())
