# Connect Cline

> Cline's Remote Servers tab, over Streamable HTTP.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add a remote server

In Cline, open **MCP Servers → Remote Servers** and fill in:

| Field | Value |
|---|---|
| Server Name | `corantic` |
| Server URL | `https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc` |
| Transport Type | Streamable HTTP |

Choose **Add Server**.

Or edit `cline_mcp_settings.json` (**MCP Servers → Configure → Configure MCP Servers**):

```json title="cline_mcp_settings.json"
{
  "mcpServers": {
    "corantic": {
      "type": "streamableHttp",
      "url": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc",
      "disabled": false
    }
  }
}
```

### Check it

corantic shows a green toggle in **MCP Servers**, with three tools.
## Good to know

- Keep `"type": "streamableHttp"`. Without it, Cline falls back to the older SSE transport, which the lab doesn't speak.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
