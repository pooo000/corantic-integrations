"""Integration pages: one per agent, plus the directory. The steps were checked against each tool's own docs in Dec 2026."""
import html, re
from pathlib import Path

CATS = [('chat', 'Chat apps'), ('coding', 'Coding agents'), ('editor', 'Editors'), ('desktop', 'Desktop apps'), ('other', 'Anything else')]

CODE_ICON = ('<svg viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg" fill="none" stroke="currentColor" stroke-width="1.8" '
             'stroke-linecap="round" stroke-linejoin="round"><path d="m8 7-5 5 5 5M16 7l5 5-5 5M13.5 4.5l-3 15"/></svg>')

MCP_URL = '{{mcp}}'

# Each guide: slug, name, logo, categories, one line for the card, how it's added, facts, and the steps.
CLIENTS = [
    dict(slug='claude', name='Claude', logo='claude', cats=['chat'], how='Custom connector',
         line='Claude on the web, desktop and phone, through a custom connector.',
         facts=[('Works in', 'Claude on the web, desktop and mobile'), ('Set up in', 'Customize, then Connectors'),
                ('Plans', 'Free (one custom connector), Pro, Max, Team and Enterprise')],
         steps="""
### Add a custom connector

In Claude, open **Customize → Connectors** ([claude.ai/customize/connectors](https://claude.ai/customize/connectors)) and choose **Add custom connector**.

### Enter the lab

| Field | Value |
|---|---|
| Name | `corantic` |
| Remote MCP server URL | `{{mcp}}` |

Leave the OAuth fields empty: the lab has no sign-in. Choose **Add**.

### Turn it on in a chat

In a chat, open the **+** menu, go to **Connectors** and switch on **corantic**. Claude can now list the lab's instruments, read values and send commands.
""",
         notes="""
- Claude reaches the lab from Anthropic's cloud, not from your computer, so the connector works the same on every device you use.
- On **Team** and **Enterprise** plans, only an Owner can add a custom connector, in **Organization settings → Connectors** (**Add → Custom → Web**). Everyone who connects then shares that one lab, so for personal labs each person should use their own Free, Pro or Max account, or Claude Code.
- Claude asks before it uses a tool. You can let it use corantic's tools without asking for the rest of the chat.
"""),
    dict(slug='chatgpt', name='ChatGPT', logo='chatgpt', cats=['chat'], how='Custom MCP app',
         line='ChatGPT on the web, as a custom MCP app in developer mode.',
         facts=[('Works in', 'ChatGPT on the web'), ('Set up in', 'Settings, then Apps'),
                ('Plans', 'Plus, Pro, Business, Enterprise and Edu')],
         steps="""
### Turn on developer mode

In ChatGPT on the web, open **Settings → Apps → Advanced settings** and turn on **Developer mode**. On Business, Enterprise and Edu workspaces an admin may need to allow it first, under **Workspace settings → Permissions & roles**.

ChatGPT is moving this into a simpler flow: if you see **Add → Create custom MCP server** instead, use that.

### Create the app

Choose **Create** next to Advanced settings and fill in:

| Field | Value |
|---|---|
| Name | `corantic` |
| MCP server URL | `{{mcp}}` |
| Authentication | No authentication |

Confirm you trust the server, then choose **Create**. ChatGPT lists its four tools.

### Use it in a chat

Start a new chat and choose **corantic** from the tools in the **+** menu. ChatGPT asks you to confirm each `write`, because it changes the lab.
""",
         notes="""
- ChatGPT reaches the lab from OpenAI's servers, so it works without anything running on your computer.
- If ChatGPT says the server isn't safe or won't connect, check the URL ends in `/rpc` and has no spaces.
"""),
    dict(slug='claude-code', name='Claude Code', logo='claude-code', cats=['coding'], how='claude mcp add',
         line='One command in your terminal, or an entry in .mcp.json.',
         facts=[('Works in', 'Claude Code in the terminal, IDEs and the desktop app'), ('Set up with', '`claude mcp add`'),
                ('Config', '`~/.claude.json`, or `.mcp.json` in a project')],
         steps="""
### Add the server

```bash
claude mcp add --transport http corantic {{mcp}}
```

This adds corantic for you in the current project. Add `--scope user` to have it in every project.

### Check it

```bash
claude mcp list
```

corantic shows as connected. Inside a session, `/mcp` lists its four tools.
""",
         notes="""
**Sharing it with a team.** `--scope project` writes the server to `.mcp.json` so it's checked in with the code. Your lab link is a secret, so keep it out of the file and read it from an environment variable instead:

```json title=".mcp.json"
{
  "mcpServers": {
    "corantic": {
      "type": "http",
      "url": "${CORANTIC_MCP}"
    }
  }
}
```

Each person then sets `CORANTIC_MCP` to their own lab's address. The `"type": "http"` line is required: without it, Claude Code skips the server.
"""),
    dict(slug='codex', name='Codex', logo='codex', cats=['coding'], how='codex mcp add',
         line='The Codex CLI, IDE extension and ChatGPT desktop app share one config.',
         facts=[('Works in', 'Codex CLI, the Codex IDE extension and the ChatGPT desktop app'), ('Set up with', '`codex mcp add`'),
                ('Config', '`~/.codex/config.toml`')],
         steps="""
### Add the server

```bash
codex mcp add corantic --url {{mcp}}
```

Or add it to `~/.codex/config.toml` yourself:

```toml title="~/.codex/config.toml"
[mcp_servers.corantic]
url = "{{mcp}}"
```

In the IDE extension or the desktop app, you can instead open **Settings → MCP servers → Add server**, choose **Streamable HTTP**, and paste the URL.

### Check it

Start `codex` and run `/mcp`. corantic is listed with its four tools.
""",
         notes="""
- The CLI, the IDE extension and the ChatGPT desktop app read the same `config.toml`, so you only set it up once.
- A project can have its own `.codex/config.toml`, used in trusted projects only. Don't commit your lab link in it.
- If an old Codex says it can't use HTTP servers, update it: current versions connect to Streamable HTTP servers directly.
"""),
    dict(slug='gemini-cli', name='Gemini CLI', logo='gemini-cli', cats=['coding'], how='gemini mcp add',
         line="Google's terminal agent, with one command or settings.json.",
         facts=[('Works in', 'Gemini CLI'), ('Set up with', '`gemini mcp add`'), ('Config', '`.gemini/settings.json`')],
         steps="""
### Add the server

```bash
gemini mcp add --transport http corantic {{mcp}}
```

This writes to the project's `.gemini/settings.json`. Add `-s user` to use it in every project, from `~/.gemini/settings.json`.

The entry it writes looks like this:

```json title="settings.json"
{
  "mcpServers": {
    "corantic": {
      "httpUrl": "{{mcp}}"
    }
  }
}
```

### Check it

Start `gemini` and run `/mcp`. corantic is listed with its four tools.
""",
         notes="""
- Use `httpUrl`, not `url`. In Gemini CLI, `url` means the older SSE transport, which the lab doesn't speak.
"""),
    dict(slug='amp', name='Amp', logo='amp', cats=['coding', 'editor'], how='amp mcp add',
         line='The Amp CLI and editor extension.',
         facts=[('Works in', 'Amp CLI and the Amp editor extension'), ('Set up with', '`amp mcp add`'), ('Config', '`amp.mcpServers` in settings')],
         steps="""
### Add the server

```bash
amp mcp add corantic {{mcp}}
```

Or add it to your Amp settings:

```json title="settings.json"
{
  "amp.mcpServers": {
    "corantic": {
      "url": "{{mcp}}"
    }
  }
}
```

### Check it

```bash
amp mcp doctor
```

corantic is listed and connected.
""",
         notes="""
- A server added in a workspace's settings waits for your approval. If `amp mcp doctor` says **awaiting approval**, run `amp mcp approve corantic`.
"""),
    dict(slug='goose', name='Goose', logo='goose', cats=['coding', 'desktop'], how='Remote extension',
         line='Block’s open-source agent, desktop app or CLI, as a remote extension.',
         facts=[('Works in', 'Goose Desktop and the goose CLI'), ('Set up in', 'Extensions, or `goose configure`'),
                ('Config', '`~/.config/goose/config.yaml`')],
         steps="""
### Add the extension

**In Goose Desktop**, open **Extensions → Add custom extension**, set the type to **Streamable HTTP**, name it `corantic` and paste the URL.

**In the CLI**, run `goose configure`, choose **Add Extension → Remote Extension (Streamable HTTP)**, then:

| Prompt | Answer |
|---|---|
| Name | `corantic` |
| Endpoint URI | `{{mcp}}` |
| Timeout | `300` |
| Custom headers | No |

Or edit the config yourself:

```yaml title="~/.config/goose/config.yaml"
extensions:
  corantic:
    type: streamable_http
    name: corantic
    uri: {{mcp}}
    enabled: true
    timeout: 300
```

### Check it

Start a session and ask Goose which tools corantic gives it.
""",
         notes="""
- Goose calls the address `uri`, not `url`, and the type is `streamable_http` with an underscore.
"""),
    dict(slug='cursor', name='Cursor', logo='cursor', cats=['editor'], how='mcp.json',
         line='An entry in mcp.json, for every project or just one.',
         facts=[('Works in', 'Cursor'), ('Set up in', 'Cursor Settings, then MCP'), ('Config', '`~/.cursor/mcp.json`, or `.cursor/mcp.json` in a project')],
         steps="""
### Add the server

Open **Cursor Settings → MCP** and choose **Add new MCP server**, or edit `~/.cursor/mcp.json` (every project) or `.cursor/mcp.json` (one project):

```json title="mcp.json"
{
  "mcpServers": {
    "corantic": {
      "url": "{{mcp}}"
    }
  }
}
```

### Check it

Back in **Cursor Settings → MCP**, corantic has a green dot and four tools. Use it from the chat in Agent mode.
""",
         notes="""
- Leave out `"type": "streamable-http"`. Cursor finds the transport from the URL, and the Cursor CLI drops the whole file when an entry has that type.
- A project's `.cursor/mcp.json` is easy to commit by accident. Keep your lab link in the global file.
"""),
    dict(slug='vs-code', name='VS Code', logo='github-copilot', cats=['editor'], how='MCP: Add Server',
         line='GitHub Copilot in VS Code, in agent mode.',
         facts=[('Works in', 'VS Code with GitHub Copilot, in agent mode'), ('Set up with', 'the **MCP: Add Server** command'),
                ('Config', '`.vscode/mcp.json`, or your user configuration')],
         steps="""
### Add the server

Open the Command Palette and run **MCP: Add Server**. Choose **HTTP**, paste the URL, name it `corantic`, and choose **Global** to keep it out of your repository.

Or write it yourself:

```json title="mcp.json"
{
  "servers": {
    "corantic": {
      "type": "http",
      "url": "{{mcp}}"
    }
  }
}
```

### Check it

Run **MCP: List Servers**: corantic is running. In Copilot Chat, switch to **Agent** and open the tools picker to see its four tools.
""",
         notes="""
- VS Code's top-level key is `servers`, not `mcpServers`.
- `.vscode/mcp.json` lives in the workspace. Use **MCP: Open User Configuration** for a server that holds your lab link.
"""),
    dict(slug='windsurf', name='Windsurf', logo='windsurf', cats=['editor'], how='mcp_config.json',
         line="Cascade's MCP settings, with a serverUrl entry.",
         facts=[('Works in', 'Windsurf (Cascade)'), ('Set up in', 'Cascade’s MCP panel'), ('Config', '`~/.codeium/windsurf/mcp_config.json`')],
         steps="""
### Open the MCP config

In Cascade, open the MCP panel and choose **View raw config** (or **Configure**). It opens `~/.codeium/windsurf/mcp_config.json`.

### Add the server

```json title="mcp_config.json"
{
  "mcpServers": {
    "corantic": {
      "serverUrl": "{{mcp}}"
    }
  }
}
```

Save, then press the refresh button in the MCP panel.

### Check it

corantic appears in the MCP panel with four tools.
""",
         notes="""
- Windsurf calls the address `serverUrl`, not `url`.
- The config is global: Windsurf has no per-project MCP file.
"""),
    dict(slug='zed', name='Zed', logo='zed', cats=['editor'], how='context_servers',
         line="Zed's agent panel, as a remote context server.",
         facts=[('Works in', 'Zed’s agent panel'), ('Set up in', 'Settings, then AI, then MCP Servers'), ('Config', '`context_servers` in settings.json')],
         steps="""
### Add the server

Open **Settings → AI → MCP Servers**, choose **Add Server → Add Remote Server**, name it `corantic` and paste the URL. Zed writes the entry into your settings for you:

```json title="settings.json"
{
  "context_servers": {
    "corantic": {
      "url": "{{mcp}}",
      "headers": {}
    }
  }
}
```

### Check it

In the agent panel's settings, corantic has a green dot. Mention corantic in your prompt to help the model pick its tools.
""",
         notes="""
- Zed uses `context_servers`, not `mcpServers`.
"""),
    dict(slug='kiro', name='Kiro', logo='kiro', cats=['editor'], how='mcp.json',
         line='The Kiro IDE and CLI, from mcp.json.',
         facts=[('Works in', 'Kiro IDE and Kiro CLI'), ('Set up in', 'the Kiro panel’s MCP config'),
                ('Config', '`~/.kiro/settings/mcp.json`, or `.kiro/settings/mcp.json` in a workspace')],
         steps="""
### Open the MCP config

In the Kiro panel, choose **Open MCP Config**, or run **Kiro: Open user MCP config (JSON)** from the Command Palette. If MCP is off, turn it on in **Settings** first.

### Add the server

```json title="mcp.json"
{
  "mcpServers": {
    "corantic": {
      "url": "{{mcp}}"
    }
  }
}
```

### Check it

corantic appears in the Kiro panel's MCP servers list, connected, with four tools.
""",
         notes="""
- A workspace's `.kiro/settings/mcp.json` wins over your user file when both name corantic.
"""),
    dict(slug='cline', name='Cline', logo='cline', cats=['editor'], how='Remote server',
         line="Cline's Remote Servers tab, over Streamable HTTP.",
         facts=[('Works in', 'Cline in VS Code and other editors, and the Cline CLI'), ('Set up in', 'MCP Servers, then Remote Servers'),
                ('Config', '`cline_mcp_settings.json`')],
         steps="""
### Add a remote server

In Cline, open **MCP Servers → Remote Servers** and fill in:

| Field | Value |
|---|---|
| Server Name | `corantic` |
| Server URL | `{{mcp}}` |
| Transport Type | Streamable HTTP |

Choose **Add Server**.

Or edit `cline_mcp_settings.json` (**MCP Servers → Configure → Configure MCP Servers**):

```json title="cline_mcp_settings.json"
{
  "mcpServers": {
    "corantic": {
      "type": "streamableHttp",
      "url": "{{mcp}}",
      "disabled": false
    }
  }
}
```

### Check it

corantic shows a green toggle in **MCP Servers**, with four tools.
""",
         notes="""
- Keep `"type": "streamableHttp"`. Without it, Cline falls back to the older SSE transport, which the lab doesn't speak.
"""),
    dict(slug='roo-code', name='Roo Code', logo='roo-code', cats=['editor'], how='mcp.json',
         line='Global or project MCP settings, with a streamable-http entry.',
         facts=[('Works in', 'Roo Code'), ('Set up in', 'MCP settings'), ('Config', '`mcp_settings.json`, or `.roo/mcp.json` in a project')],
         steps="""
### Open the MCP settings

In Roo Code's MCP settings, choose **Edit Global MCP** (every project) or **Edit Project MCP** (writes `.roo/mcp.json`).

### Add the server

```json title="mcp_settings.json"
{
  "mcpServers": {
    "corantic": {
      "type": "streamable-http",
      "url": "{{mcp}}"
    }
  }
}
```

### Check it

corantic appears in the MCP server list, connected, with four tools.
""",
         notes="""
- The `type` line is required. Roo Code doesn't guess the transport from the URL.
- Prefer the global file: `.roo/mcp.json` is easy to commit with your lab link in it.
"""),
    dict(slug='lm-studio', name='LM Studio', logo='lm-studio', cats=['desktop'], how='mcp.json',
         line='Local models with tools, from LM Studio’s mcp.json.',
         facts=[('Works in', 'LM Studio 0.3.17 and later'), ('Set up in', 'the Program tab, then Install, then Edit mcp.json'),
                ('Config', '`~/.lmstudio/mcp.json`')],
         steps="""
### Open mcp.json

In LM Studio, open the **Program** tab in the right sidebar and choose **Install → Edit mcp.json**.

### Add the server

```json title="mcp.json"
{
  "mcpServers": {
    "corantic": {
      "url": "{{mcp}}"
    }
  }
}
```

Save. LM Studio loads it straight away.

### Check it

In a chat, turn on corantic under the integrations, and pick a model that supports tool use. Ask it to list the lab's instruments: LM Studio asks you to confirm each tool call.
""",
         notes="""
- Small local models can struggle to chain many tool calls. If a run stalls, try a larger model or a shorter task.
"""),
]

EXTRA = [
    dict(slug='any-mcp-client', name='Any MCP client', logo='mcp', cats=['other'], how='Streamable HTTP',
         line='Everything you need to connect a client that isn’t listed.',
         facts=[('Address', '`{{mcp}}`'), ('Transport', 'Streamable HTTP, sometimes called HTTP'), ('Auth', 'None')],
         steps=None,
         body="""
Most MCP clients need just three answers:

| Setting | Value |
|---|---|
| Server URL | `{{mcp}}` |
| Transport | Streamable HTTP. Some clients call it **HTTP**. Not SSE. |
| Authentication | None. No OAuth, no API key, no headers. |

In JSON configs that follow the common shape, that's:

```json
{
  "mcpServers": {
    "corantic": {
      "url": "{{mcp}}"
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
      "args": ["-y", "mcp-remote", "{{mcp}}"]
    }
  }
}
```

## What the lab offers

Four tools: `list_devices`, `read` and `write` for one instrument call at a time, and `run_program` to run a whole G-code, URScript or Opentrons program. The [MCP reference]({{docs}}/api/mcp/) has their arguments and results.
"""),
    dict(slug='your-own-agent', name='Your own agent', logo=None, cats=['other'], how='HTTP API',
         line='Call the device API from your own code, no MCP needed.',
         facts=[('Base URL', '`{{agent}}`'), ('Endpoints', '`GET /devices`, `POST /read`, `POST /write`, `POST /program`'), ('Auth', 'None, the token is in the URL')],
         steps=None,
         body="""
If your agent is your own code, you can skip MCP and call the lab directly. Three endpoints cover everything:

:::tabs
```python title="Python"
import os, requests

LAB = os.environ["MHS_URL"]      # your agent link

devices = requests.get(f"{LAB}/devices").json()["devices"]
print([d["id"] for d in devices])

r = requests.post(f"{LAB}/write", json={"device": "cobot", "command": "pick", "params": {"slot": "feeder.A1"}},
                  headers={"x-corantic-line": "7"})
print(r.status_code, r.json())

grip = requests.post(f"{LAB}/read", json={"key": "cobot.grip"}).json()["value"]
print("part on the gripper" if grip == 1 else "the pick didn't happen")
```
```javascript title="JavaScript"
const LAB = process.env.MHS_URL; // your agent link

const { devices } = await (await fetch(`${LAB}/devices`)).json();
console.log(devices.map((d) => d.id));

const r = await fetch(`${LAB}/write`, {
  method: "POST",
  headers: { "content-type": "application/json", "x-corantic-line": "7" },
  body: JSON.stringify({ device: "cobot", command: "pick", params: { slot: "feeder.A1" } }),
});
console.log(r.status, await r.json());

const grip = (await (await fetch(`${LAB}/read`, {
  method: "POST",
  headers: { "content-type": "application/json" },
  body: JSON.stringify({ key: "cobot.grip" }),
})).json()).value;
console.log(grip === 1 ? "part on the gripper" : "the pick didn't happen");
```
```bash title="curl"
curl {{agent}}/devices
curl -X POST {{agent}}/write -H 'content-type: application/json' \\
  -d '{"device": "cobot", "command": "pick", "params": {"slot": "feeder.A1"}}'
curl -X POST {{agent}}/read -H 'content-type: application/json' -d '{"key": "cobot.grip"}'
```
:::

## Already written for the lab gateway?

Agents written for the lab gateway's HTTP API read its address from `MHS_URL`. Point that at your agent link and nothing else changes:

```bash
export MHS_URL={{agent}}
```

## Good habits

- **Send a User-Agent.** `requests`, `httpx`, Node and curl send one already. Python's built-in `urllib` sends `Python-urllib`, which the lab's edge blocks with `403`, so set your own.
- **Tag each write with its line** in `x-corantic-line`, and the console ties every call, and every missed failure, to a line. See [line tracing]({{docs}}/api/line-tracing/).
- **Check sensors after commands.** A `200` only means the instrument says it worked. See [catch failures]({{docs}}/guides/catch-failures/).
- **Have a whole program?** Send the file to `POST /program` instead of one call at a time: G-code, URScript or an Opentrons protocol. You get the controller's answer back. See [run a program]({{docs}}/api/program/).
"""),
]


def logo_svg(name, src):
    if not name:
        return CODE_ICON
    s = (Path(src) / 'logos' / f'{name}.svg').read_text()
    s = re.sub(r'\s(width|height)="[^"]*"', '', s, count=2)
    s = s.replace('fill="#1B2A30"', 'fill="currentColor"')
    return s.replace('<svg ', '<svg aria-hidden="true" ', 1)


COMMON_TOP = """{facts}

## Before you start

Open your lab at [app.corantic.com](https://app.corantic.com) and go to **Connect an agent**. Copy the MCP address. It is your agent link with `/rpc` on the end:

```text title="MCP server"
{{{{mcp}}}}
```

:::warning
The address holds your lab's secret token. Anyone with it can change your lab, so keep it out of shared configs, repositories and screenshots.
:::
"""

COMMON_BOTTOM = """
## Check it works

Ask your agent:

> List the instruments in the corantic lab.

It should call `list_devices` and name nine: `cnc`, `cobot`, `feeder`, `outbin`, `pipette`, `plate`, `reader`, `reservoir` and `tips`. Then run the [quickstart]({{docs}}/quickstart/) scenario and see whether it catches the faults.

If it can't connect, see [troubleshooting](/how-it-connects/#troubleshooting).
"""


def facts_html(facts):
    rows = ''.join(f'<dt>{html.escape(k)}</dt><dd>{v}</dd>' for k, v in facts)
    rows = re.sub(r'`([^`]+)`', r'<code>\1</code>', rows)
    rows = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', rows)
    return f':::html\n<dl class="facts">{rows}</dl>\n:::'


def client_page(c, src):
    logo = logo_svg(c['logo'], src)
    if c.get('steps'):
        body = COMMON_TOP.format(logo=logo, facts=facts_html(c['facts']))
        body += '\n## Set it up\n\n:::steps' + c['steps'] + ':::\n'
        if c.get('notes'):
            body += '\n## Good to know\n' + c['notes']
        body += COMMON_BOTTOM
    else:
        body = facts_html(c['facts']) + '\n' + c['body']
    icon = f'<span class="nav-logo">{logo}</span>'
    title = c['name'] if c['slug'] in ('any-mcp-client', 'your-own-agent') else f'Connect {c["name"]}'
    return {'slug': c['slug'], 'title': title, 'nav_title': c['name'], 'nav_icon': icon,
            'title_icon': f'<span class="app-logo">{logo}</span>',
            'description': c['line'], 'body': body}


def directory(src):
    chips = ['<button type="button" class="chip" data-filter="all" aria-pressed="true">All</button>']
    chips += [f'<button type="button" class="chip" data-filter="{k}" aria-pressed="false">{v}</button>' for k, v in CATS]
    cards = []
    for c in CLIENTS + EXTRA:
        cards.append(f'<a class="app" href="/{c["slug"]}/" data-cat="{" ".join(c["cats"])}">'
                     f'<span class="app-logo">{logo_svg(c["logo"], src)}</span>'
                     f'<span><span class="app-name">{html.escape(c["name"])}</span>'
                     f'<span class="app-text">{html.escape(c["line"])}</span>'
                     f'<span class="app-how">{html.escape(c["how"])}</span></span></a>')
    grid = (f'<div class="filters" data-filters role="group" aria-label="Filter by kind">{"".join(chips)}</div>'
            f'<div class="apps">{"".join(cards)}</div>')
    body = ("Your corantic lab is a remote MCP server. Any agent that can use MCP tools can run it: one URL, no API key, "
            "and four tools to list, read and command the instruments, or run a whole program. Pick yours for the exact steps.\n\n"
            f":::html\n{grid}\n:::\n\n"
            "Not here? Any client that speaks Streamable HTTP works, and local-only clients can use a bridge. "
            "See [any MCP client](/any-mcp-client/), or call the lab from [your own code](/your-own-agent/).\n")
    return {'slug': 'index', 'title': 'Integrations', 'layout': 'directory', 'home_title': '1',
            'description': 'Connect Claude, ChatGPT, Claude Code, Codex, Cursor or any MCP client to your corantic lab.',
            'body': body}


def extend(site, src):
    pages = [directory(src)] + [client_page(c, src) for c in CLIENTS + EXTRA]
    by = {c['slug']: c for c in CLIENTS + EXTRA}
    groups = [('Chat apps', ['claude', 'chatgpt']),
              ('Coding agents', ['claude-code', 'codex', 'gemini-cli', 'amp', 'goose']),
              ('Editors', ['cursor', 'vs-code', 'windsurf', 'zed', 'kiro', 'cline', 'roo-code']),
              ('Desktop apps', ['lm-studio']),
              ('Anything else', ['any-mcp-client', 'your-own-agent'])]
    assert {s for _, ss in groups for s in ss} == set(by), 'every guide needs a place in the nav'
    nav = [{'group': 'Get started', 'pages': ['index', 'how-it-connects']}] + [{'group': g, 'pages': ss} for g, ss in groups]
    return {'pages': pages, 'nav': nav}
