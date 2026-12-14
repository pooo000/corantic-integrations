# Connect Zed

> Zed's agent panel, as a remote context server.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add the server

Open **Settings → AI → MCP Servers**, choose **Add Server → Add Remote Server**, name it `corantic` and paste the URL. Zed writes the entry into your settings for you:

```json title="settings.json"
{
  "context_servers": {
    "corantic": {
      "url": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc",
      "headers": {}
    }
  }
}
```

### Check it

In the agent panel's settings, corantic has a green dot. Mention corantic in your prompt to help the model pick its tools.
## Good to know

- Zed uses `context_servers`, not `mcpServers`.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
