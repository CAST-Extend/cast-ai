# CAST AI Toolkit

A collection of skills, prompts, and plugins that build on CAST Software's MCP capabilities (Imaging, Highlight, Gatekeeper).

Each toolkit packages an AI-assisted engineering workflow grounded in CAST Software Intelligence. Some toolkits include adapters for AI coding tools such as GitHub Copilot, Claude Code, Cursor, Gemini, and Kiro. Which tools a toolkit works with varies, and nothing here is guaranteed to work with every tool. Check each toolkit's README for what it supports.

## Repository structure

```
official/       built and maintained by CAST
community/      contributed by the community — not maintained, reviewed, or supported by CAST
```

### Toolkit layout

```
<toolkit-name>/
  README.md           standardized description (see template in .github/CONTRIBUTING.md)
  skills/             prompt definitions
  copilot/            GitHub Copilot adapter (.github/, .vscode/)
  claude/             Claude Code adapter (.claude/)
  cursor/             Cursor adapter (.cursor/)
  gemini/             Gemini Code Assist adapter
```

Not every toolkit supports every provider. Check the toolkit's README for the list of available adapters.

## Using a toolkit

1. Browse `official/` and pick the toolkit that fits your use case.
2. Check its README for prerequisites (CAST products, MCP config, LLM access).
3. Copy the provider adapter folder contents into the root of your project repository.

## Toolkits

See [`official/`](official/) for toolkits built and maintained by CAST.

See [`community/`](community/) for toolkits contributed and maintained by the community. CAST does not review, validate, or maintain these — use at your own discretion.

## Contributing

See [CONTRIBUTING.md](.github/CONTRIBUTING.md).

## Questions

For any question, contact m.yin@castsoftware.com.

## License

[MIT](LICENSE)
