# Connect Claude

> Claude on the web, desktop and phone, through a custom connector.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add a custom connector

In Claude, open **Customize → Connectors** ([claude.ai/customize/connectors](https://claude.ai/customize/connectors)) and choose **Add custom connector**.

### Enter the lab

| Field | Value |
|---|---|
| Name | `corantic` |
| Remote MCP server URL | `https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc` |

Leave the OAuth fields empty: the lab has no sign-in. Choose **Add**.

### Turn it on in a chat

In a chat, open the **+** menu, go to **Connectors** and switch on **corantic**. Claude can now list the lab's instruments, read values and send commands.
## Good to know

- Claude reaches the lab from Anthropic's cloud, not from your computer, so the connector works the same on every device you use.
- On **Team** and **Enterprise** plans, only an Owner can add a custom connector, in **Organization settings → Connectors** (**Add → Custom → Web**). Everyone who connects then shares that one lab, so for personal labs each person should use their own Free, Pro or Max account, or Claude Code.
- Claude asks before it uses a tool. You can let it use corantic's tools without asking for the rest of the chat.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
