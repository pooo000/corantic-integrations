# Connect Roo Code

> Global or project MCP settings, with a streamable-http entry.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Open the MCP settings

In Roo Code's MCP settings, choose **Edit Global MCP** (every project) or **Edit Project MCP** (writes `.roo/mcp.json`).

### Add the server

```json title="mcp_settings.json"
{
  "mcpServers": {
    "corantic": {
      "type": "streamable-http",
      "url": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"
    }
  }
}
```

### Check it

corantic appears in the MCP server list, connected, with three tools.
## Good to know

- The `type` line is required. Roo Code doesn't guess the transport from the URL.
- Prefer the global file: `.roo/mcp.json` is easy to commit with your lab link in it.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
