# Any MCP client

> Everything you need to connect a client that isn’t listed.

Most MCP clients need just three answers:

| Setting | Value |
|---|---|
| Server URL | `https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc` |
| Transport | Streamable HTTP. Some clients call it **HTTP**. Not SSE. |
| Authentication | None. No OAuth, no API key, no headers. |

In JSON configs that follow the common shape, that's:

```json
{
  "mcpServers": {
    "corantic": {
      "url": "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"
    }
  }
}
```

Some clients want a type alongside the URL, like `"type": "http"`, `"type": "streamable-http"` or `"type": "streamableHttp"`. Use whichever word your client documents for Streamable HTTP.

## Clients that only run local servers

If your client only starts local (stdio) servers, bridge to the lab with `mcp-remote`, a small open-source proxy that needs Node.js:

```json
{
  "mcpServers": {
    "corantic": {
      "command": "npx",
      "args": ["-y", "mcp-remote", "https://app.corantic.com/a/YOUR-LAB-TOKEN/rpc"]
    }
  }
}
```

## What the lab offers

Four tools: `list_devices`, `read` and `write` for one instrument call at a time, and `run_program` to run a whole G-code, URScript or Opentrons program. The [MCP reference](https://docs.corantic.com/api/mcp/) has their arguments and results.
