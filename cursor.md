# Connect Cursor

> An entry in mcp.json, for every project or just one.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add the server

Open **Cursor Settings → MCP** and choose **Add new MCP server**, or edit `~/.cursor/mcp.json` (every project) or `.cursor/mcp.json` (one project):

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

Back in **Cursor Settings → MCP**, corantic has a green dot and three tools. Use it from the chat in Agent mode.
## Good to know

- Leave out `"type": "streamable-http"`. Cursor finds the transport from the URL, and the Cursor CLI drops the whole file when an entry has that type.
- A project's `.cursor/mcp.json` is easy to commit by accident. Keep your lab link in the global file.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
