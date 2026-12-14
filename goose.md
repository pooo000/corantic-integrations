# Connect Goose

> Block’s open-source agent, desktop app or CLI, as a remote extension.

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
## Set it up

### Add the extension

**In Goose Desktop**, open **Extensions → Add custom extension**, set the type to **Streamable HTTP**, name it `corantic` and paste the URL.

**In the CLI**, run `goose configure`, choose **Add Extension → Remote Extension (Streamable HTTP)**, then:

| Prompt | Answer |
|---|---|
| Name | `corantic` |
| Endpoint URI | `https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc` |
| Timeout | `300` |
| Custom headers | No |

Or edit the config yourself:

```yaml title="~/.config/goose/config.yaml"
extensions:
  corantic:
    type: streamable_http
    name: corantic
    uri: https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
    enabled: true
    timeout: 300
```

### Check it

Start a session and ask Goose which tools corantic gives it.
## Good to know

- Goose calls the address `uri`, not `url`, and the type is `streamable_http` with an underscore.

## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart](https://docs.corantic.com/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
