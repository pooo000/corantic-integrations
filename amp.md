# Connect Amp

> The Amp CLI and editor extension.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add the server

```bash
amp mcp add corantic https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

Or add it to your Amp settings:

```json title="settings.json"
{
  "amp.mcpServers": {
    "corantic": {
      "url": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"
    }
  }
}
```

### Check it

```bash
amp mcp doctor
```

corantic is listed and connected.
## Good to know

- A server added in a workspace's settings waits for your approval. If `amp mcp doctor` says **awaiting approval**, run `amp mcp approve corantic`.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
