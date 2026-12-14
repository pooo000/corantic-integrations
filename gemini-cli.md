# Connect Gemini CLI

> Google's terminal agent, with one command or settings.json.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add the server

```bash
gemini mcp add --transport http corantic https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

This writes to the project's `.gemini/settings.json`. Add `-s user` to use it in every project, from `~/.gemini/settings.json`.

The entry it writes looks like this:

```json title="settings.json"
{
  "mcpServers": {
    "corantic": {
      "httpUrl": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"
    }
  }
}
```

### Check it

Start `gemini` and run `/mcp`. corantic is listed with its three tools.
## Good to know

- Use `httpUrl`, not `url`. In Gemini CLI, `url` means the older SSE transport, which the lab doesn't speak.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
