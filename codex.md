# Connect Codex

> The Codex CLI, IDE extension and ChatGPT desktop app share one config.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add the server

```bash
codex mcp add corantic --url https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

Or add it to `~/.codex/config.toml` yourself:

```toml title="~/.codex/config.toml"
[mcp_servers.corantic]
url = "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"
```

In the IDE extension or the desktop app, you can instead open **Settings → MCP servers → Add server**, choose **Streamable HTTP**, and paste the URL.

### Check it

Start `codex` and run `/mcp`. corantic is listed with its three tools.
## Good to know

- The CLI, the IDE extension and the ChatGPT desktop app read the same `config.toml`, so you only set it up once.
- A project can have its own `.codex/config.toml`, used in trusted projects only. Don't commit your lab link in it.
- If an old Codex says it can't use HTTP servers, update it: current versions connect to Streamable HTTP servers directly.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
