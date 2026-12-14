# Connect VS Code

> GitHub Copilot in VS Code, in agent mode.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add the server

Open the Command Palette and run **MCP: Add Server**. Choose **HTTP**, paste the URL, name it `corantic`, and choose **Global** to keep it out of your repository.

Or write it yourself:

```json title="mcp.json"
{
  "servers": {
    "corantic": {
      "type": "http",
      "url": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"
    }
  }
}
```

### Check it

Run **MCP: List Servers**: corantic is running. In Copilot Chat, switch to **Agent** and open the tools picker to see its three tools.
## Good to know

- VS Code's top-level key is `servers`, not `mcpServers`.
- `.vscode/mcp.json` lives in the workspace. Use **MCP: Open User Configuration** for a server that holds your lab link.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
