# Connect Claude Code

> One command in your terminal, or an entry in .mcp.json.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add the server

```bash
claude mcp add --transport http corantic https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

This adds corantic for you in the current project. Add `--scope user` to have it in every project.

### Check it

```bash
claude mcp list
```

corantic shows as connected. Inside a session, `/mcp` lists its three tools.
## Good to know

**Sharing it with a team.** `--scope project` writes the server to `.mcp.json` so it's checked in with the code. Your lab link is a secret, so keep it out of the file and read it from an environment variable instead:

```json title=".mcp.json"
{
  "mcpServers": {
    "corantic": {
      "type": "http",
      "url": "${CORANTIC_MCP}"
    }
  }
}
```

Each person then sets `CORANTIC_MCP` to their own lab's address. The `"type": "http"` line is required: without it, Claude Code skips the server.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
