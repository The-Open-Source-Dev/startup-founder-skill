# Startup Founder Skill

**Find the riskiest assumption in your startup idea and decide what to test first.**

The skill researches competitors, runs a structured debate, and delivers a startup scorecard in a PDF. It works with **Claude Code**, **Codex**, **Cursor**, **Google Antigravity**, **GitHub Copilot**, and other agents that support the Agent Skills format.

[![Download skill ZIP](assets/download-skill.png)](https://github.com/The-Open-Source-Dev/startup-founder-skill/releases/latest/download/startup-validation.zip)

[Copy the install prompt](#install-with-one-prompt) · [See the PDF scorecard](#pdf-scorecard-preview) · [Find your agent’s setup path](#manual-installation-and-github-cli)

![Workflow preview follows an idea through competitor research, a subagent debate, simulated pricing, and the first real test.](assets/validation-workflow.gif)

## Install with one prompt

Paste this into your coding agent with web and file access.

```text
Download and install the Startup Founder Skill from this GitHub release.
https://github.com/The-Open-Source-Dev/startup-founder-skill/releases/latest/download/startup-validation.zip

Extract the ZIP and keep startup-validation, its SKILL.md, references, and
scripts together. Use the following project-scoped installation path.

Claude Code: .claude/skills/startup-validation/
Codex, Cursor, or Google Antigravity: .agents/skills/startup-validation/
GitHub Copilot: .github/skills/startup-validation/
Other coding agents: use this host's documented Agent Skills directory.

If installation is unavailable or a copy is already installed, stage the
downloaded folder in the workspace. Confirm the folder containing SKILL.md.
```

## From idea to first test

| Step | What the report gives you |
| --- | --- |
| Competitor research | Who serves the same buyer, how each product works, and where your startup could win or fall behind |
| Subagent debate | Independent opening arguments, cross-examination, votes, and evidence that would change each reviewer's mind |
| Buyer and pricing scenarios | Fictional buyer profiles with purchase context, price responses, objections, and feature feedback |
| First real test | A recruitable audience, a measurable outcome, and a rule for advancing or stopping |

## PDF scorecard preview

![Illustrative scorecard with animated ratings for marketing difficulty, growth potential, customer demand, and success potential.](assets/scorecard-preview.gif)

The PDF ends with seven ratings out of 10. Each includes a rationale and confidence level. The report covers marketing difficulty, growth potential, success potential, customer demand, competitive differentiation, monetization potential, and execution feasibility.

For marketing difficulty, **10 means hardest**. The other ratings use **10 for strongest**. The PDF labels simulated answers and identifies findings based on sources or observed behavior.

## Use the skill

Ask your agent to use `startup-validation` by name. Claude Code and Antigravity can use `/startup-validation`. In Codex, use `$startup-validation`. If the skill does not appear, open a new session in the project where you installed it.

```text
Use the startup-validation skill to evaluate a shift-swap app for independent cafés
in the U.S. Compare $19, $39, and $59 per location per month and give me
a PDF with the first real experiment I should run.
```

The included PDF renderer uses Python and ReportLab. Agents can also use their available PDF tools. When live subagents are unavailable, the skill labels the debate as simulated roleplay.

## Manual installation and GitHub CLI

Copy the entire `startup-validation` folder out of the ZIP into the skills directory for your agent. Use a project directory for the current repository or a user directory for your local projects.

| Agent | Project skills directory | User skills directory |
| --- | --- | --- |
| Claude Code | `.claude/skills/` | `~/.claude/skills/` · [Claude Code docs](https://code.claude.com/docs/en/skills#skills-locations) |
| Codex | `.agents/skills/` | `~/.agents/skills/` · [OpenAI docs](https://developers.openai.com/api/reference/cli) |
| Cursor | `.agents/skills/` or `.cursor/skills/` | `~/.cursor/skills/` · [Cursor docs](https://cursor.com/help/customization/skills) |
| Google Antigravity | `.agents/skills/` | `~/.gemini/config/skills/` · [Antigravity docs](https://antigravity.google/docs/skills) |
| GitHub Copilot | `.github/skills/` or `.agents/skills/` | `~/.copilot/skills/` · [Copilot docs](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) |
| Other coding agents | Use the directory documented by your agent. | Agents with workspace file access can also read the extracted `SKILL.md` directly. [Agent Skills specification](https://agentskills.io/specification) |

With a recent GitHub CLI, run this from the target project. Replace `codex` with the agent identifier for your editor. Run `gh skill install --help` to see the identifiers available in your version. [GitHub CLI docs](https://cli.github.com/manual/gh_skill_install)

```sh
gh skill install The-Open-Source-Dev/startup-founder-skill startup-validation --agent codex --scope project
```

[Read the skill instructions](skills/startup-validation/SKILL.md) · [Browse releases](https://github.com/The-Open-Source-Dev/startup-founder-skill/releases)
