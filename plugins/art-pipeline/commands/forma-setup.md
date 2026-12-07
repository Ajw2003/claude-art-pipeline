---
description: One-time preflight - check that Forma runs on this machine and that the art-pipeline gate will treat it as a build tool
---

Check that Forma works here, change nothing, and report. Do these in order and quote each result.

1. Node is needed for `npx`: run `node --version`. If the command is missing, stop and tell the
   user to install Node.js from nodejs.org and open a new terminal; nothing else can pass without it.
2. Load the tool's own spec, which also proves `npx` can fetch the package (first run downloads it):

   ```bash
   npx -y forma-3d spec
   ```

   Report the first line of its output. If it fails, report the exact error; do not retry with a
   different package name.
3. Build a one-box test model in memory. It has no `--out`, `--render` or `--draw`, so it writes no
   file, is not a build and costs no budget:

   ```bash
   npx -y forma-3d eval --strict --critique <<'EOF'
   smoke = box(1, 1, 1) | cut(cyl(0.2, 2))
   EOF
   ```

   It passes only if the output has `WT=ok NM=0`. Quote that line.
4. Show how the gate sees Forma: `python "${CLAUDE_PLUGIN_ROOT}/scripts/approve.py" status`. If the
   command is refused or `python` is missing, say so; the hooks cannot run without Python 3.
5. Finish with one table: Node, Forma package, test model, gate - each PASS or FAIL with the reason.
   Then the next step: `/art-pipeline:forma <what to make>`. Mention once that Forma's MCP server is
   optional and is not wired in on purpose, because the approval hooks cannot see MCP tools
   (`claude mcp add forma -- npx -y -p forma-3d forma-3d-mcp` adds it for exploring only).
