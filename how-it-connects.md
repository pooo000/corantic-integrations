# How connecting works

> Your lab is a remote MCP server at one private URL. What that means for set-up, safety and troubleshooting.

## One address

Every lab is its own MCP server. Its address is your agent link with `/rpc` on the end:

```text title="MCP server"
https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc
```

Find it in your lab at [app.corantic.com](https://app.corantic.com), on the **Connect an agent** page.

| | |
|---|---|
| Transport | Streamable HTTP, sometimes listed as **HTTP**. Not SSE. |
| Authentication | None. The token in the URL is the key, so there's no OAuth, API key or header to set. |
| Tools | `list_devices`, `read`, `write` and `run_program` |

The tools let your agent see every instrument, read any value, send any command, and run a whole program, exactly like the [device API](https://docs.corantic.com/api/overview/).

## Keep it private

The token in the address is the only thing that guards your lab. Anyone who has it can drive your instruments and reset your runs.

- Put the address in your user or global config, not in a project file that gets committed.
- If a tool supports environment variables in its config, keep the address in one.
- Don't paste it into shared chats, issues or screenshots.

Your **console link** is a different address, for you, not your agent. Never give it to an agent: it can load scenarios and read the faults you armed.

## Troubleshooting

| What you see | Why | Fix |
|---|---|---|
| `404 Not Found` | The address is missing `/rpc`, has a typo, or is your console link | Copy the MCP address again from **Connect an agent** |
| `405 Method Not Allowed` | The client is trying the older SSE transport | Pick **Streamable HTTP** or **HTTP** as the transport |
| `403 Forbidden` from Cloudflare | The client sent a blocked user agent, such as Python's built-in `urllib` | Set your own `User-Agent` header |
| Asks you to sign in | The client expects OAuth | Choose no authentication; there's nothing to sign in to |
| Connected, but no tools | The client hasn't reloaded its servers | Restart or refresh the client's MCP list |
| Tools work, but the lab looks wrong | The agent is on a different lab | Check the token matches the lab open in your console |

Still stuck? Every tool's own page has its quirks under **Good to know**, and the [MCP reference](https://docs.corantic.com/api/mcp/) has raw requests to test with curl.
