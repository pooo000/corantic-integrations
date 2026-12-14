# Connect ChatGPT

> ChatGPT on the web, as a custom MCP app in developer mode.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Turn on developer mode

In ChatGPT on the web, open **Settings → Apps → Advanced settings** and turn on **Developer mode**. On Business, Enterprise and Edu workspaces an admin may need to allow it first, under **Workspace settings → Permissions & roles**.

ChatGPT is moving this into a simpler flow: if you see **Add → Create custom MCP server** instead, use that.

### Create the app

Choose **Create** next to Advanced settings and fill in:

| Field | Value |
|---|---|
| Name | `corantic` |
| MCP server URL | `https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc` |
| Authentication | No authentication |

Confirm you trust the server, then choose **Create**. ChatGPT lists its three tools.

### Use it in a chat

Start a new chat and choose **corantic** from the tools in the **+** menu. ChatGPT asks you to confirm each `write`, because it changes the lab.
## Good to know

- ChatGPT reaches the lab from OpenAI's servers, so it works without anything running on your computer.
- If ChatGPT says the server isn't safe or won't connect, check the URL ends in `/rpc` and has no spaces.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
