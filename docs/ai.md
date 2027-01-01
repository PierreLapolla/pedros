---
icon: lucide/bot
description: Give coding assistants the pedros docs through llms.txt, or install the bundled agent skill.
---

# Using pedros with AI

## llms.txt

This site publishes its docs in the [llms.txt](https://llmstxt.org/) format,
for coding assistants and LLMs:

- [`llms.txt`](https://pierrelapolla.github.io/pedros/llms.txt): an index of
  every page, with one-line descriptions and links to their Markdown source
- [`llms-full.txt`](https://pierrelapolla.github.io/pedros/llms-full.txt):
  every page concatenated into one file, to paste or load as context in one go

Point your assistant at one of these URLs, e.g. "read
https://pierrelapolla.github.io/pedros/llms-full.txt, then add timing to
this function".

## Agent skill

pedros ships an [agent skill](https://agentskills.io/) inside the package,
so it always matches the installed version. It tells coding agents to use
pedros instead of hand-rolled logging, progress bars, and timing/error
handling, and lists the non-obvious defaults.

To install it into your project, run [Library Skills](https://library-skills.io/)
from your project directory:

```bash
uvx library-skills
```

Select the pedros skill, then `.agents/skills` for Codex and most agents, or
`.claude/skills` for Claude Code.

Agents can also read it directly, without installing it:

- In an environment with pedros installed:
  `<site-packages>/pedros/.agents/skills/pedros/SKILL.md`. To print the
  exact path:

    ```bash
    python -c "import pathlib, pedros; print(pathlib.Path(pedros.__file__).parent / '.agents/skills/pedros/SKILL.md')"
    ```

- From GitHub:
  [`src/pedros/.agents/skills/pedros/SKILL.md`](https://github.com/pierrelapolla/pedros/blob/master/src/pedros/.agents/skills/pedros/SKILL.md)
