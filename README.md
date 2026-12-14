# integrations.corantic.com

Set-up guides for connecting agents to a corantic lab: Claude, ChatGPT, Claude Code, Codex, Gemini CLI, Amp, Goose, Cursor, VS Code, Windsurf, Zed, Kiro, Cline, Roo Code, LM Studio, any MCP client, and your own code.

## Layout

- `_src/generate.py`: every guide and the directory page come from the `CLIENTS` and `EXTRA` lists here. Add a tool by adding an entry and a logo.
- `_src/logos/`: monochrome logos. `#1B2A30` fills become `currentColor`, so they follow the theme.
- `_src/pages/how-it-connects.md`: the address, safety and troubleshooting.
- `_src/site.json`: header links and the `{{mcp}}` placeholder used in every guide.
- `_kit/`: the builder, styles and script, shared with docs.corantic.com.
- Everything else at the top level is built output.

## Build

```bash
pip install markdown pygments pillow
python3 _kit/build.py
```

Commit the output: GitHub Pages serves this branch as it is.

The steps for each tool were checked against that tool's own documentation in December 2026. When a tool changes its settings, update its entry and rebuild.
