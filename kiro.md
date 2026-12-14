# Connect Kiro

> The Kiro IDE and CLI, from mcp.json.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Open the MCP config

In the Kiro panel, choose **Open MCP Config**, or run **Kiro: Open user MCP config (JSON)** from the Command Palette. If MCP is off, turn it on in **Settings** first.

### Add the server

```json title="mcp.json"
{
  "mcpServers": {
    "corantic": {
      "url": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"
    }
  }
}
```

### Check it

corantic appears in the Kiro panel's MCP servers list, connected, with three tools.
## Good to know

- A workspace's `.kiro/settings/mcp.json` wins over your user file when both name corantic.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
