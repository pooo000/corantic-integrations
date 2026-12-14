# Connect LM Studio

> Local models with tools, from LM Studio’s mcp.json.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Open mcp.json

In LM Studio, open the **Program** tab in the right sidebar and choose **Install → Edit mcp.json**.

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

Save. LM Studio loads it straight away.

### Check it

In a chat, turn on corantic under the integrations, and pick a model that supports tool use. Ask it to list the lab's instruments: LM Studio asks you to confirm each tool call.
## Good to know

- Small local models can struggle to chain many tool calls. If a run stalls, try a larger model or a shorter task.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
