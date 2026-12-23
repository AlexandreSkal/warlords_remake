#!/usr/bin/env bash
# Run a Python file inside the open editor through Unreal MCP.
# The script's stdout is captured to a file and printed here.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
script="$(realpath "$1")"; shift || true
out="${UE_PY_OUT:-/tmp/claude-1000/ue_py_out.txt}"
: > "$out"
code=$(python3 - "$script" "$out" "$*" <<'PY'
import json, sys
script, out, args = sys.argv[1], sys.argv[2], sys.argv[3]
src = ("import sys, io, traceback\n"
       f"sys.argv = [{script!r}] + {args.split()!r}\n"
       f"_f = open({out!r}, 'w'); _o = sys.stdout; sys.stdout = _f\n"
       "try:\n"
       f"    exec(compile(open({script!r}).read(), {script!r}, 'exec'), {{'__name__': '__main__'}})\n"
       "except Exception:\n"
       "    traceback.print_exc(file=_f)\n"
       "finally:\n"
       "    sys.stdout = _o; _f.close()\n")
print(json.dumps({"toolset_name": "editor_toolset.toolsets.python_scripting.PythonScriptingTools",
                  "tool_name": "execute_python",
                  "arguments": {"script": {"language": "python", "content": src}}}))
PY
)
python3 "$here/mcp_call.py" call_tool "$code" | python3 -c "import json,sys; r=json.load(sys.stdin)['result']; print('MCP error:', r['content'][0]['text']) if r.get('isError') else None"
cat "$out"
