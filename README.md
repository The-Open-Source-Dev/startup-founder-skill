# Startup Founder Skill

Pressure-test a startup before you build it. Compare real competitors, debate the business, explore pricing with simulated buyers, and turn the findings into a PDF with the first test to run.

[![Download skill ZIP](assets/download-skill.png)](https://github.com/The-Open-Source-Dev/startup-founder-skill/releases/latest/download/startup-validation.zip)

![Animated workflow showing competitor research, a subagent debate, pricing scenarios, and the final scorecard](assets/validation-workflow.gif)

## Install with one prompt

Paste this into an AI coding agent with web and file access. Add your startup idea on the last line to run the skill right away.

```text
Download the Startup Founder Skill from this GitHub release:
https://github.com/The-Open-Source-Dev/startup-founder-skill/releases/latest/download/startup-validation.zip

Extract the ZIP and read startup-validation/SKILL.md. Keep the entire
startup-validation folder together, including references and scripts.
If this agent supports installable skills, install the folder in the
configured skills directory. If it uses project instructions instead,
keep the folder in this workspace and apply SKILL.md directly. If a version
is already installed, stage this copy in the workspace.

If I include a startup idea below, run the skill on it. Research current
competitors, use live subagents for the debate when available, and label
all fictional buyer responses and roleplay as simulated. Compare the
prices I provide and produce a PDF ending with the startup scorecard.
If I leave the idea blank, confirm setup and tell me how to invoke it.
Report the folder you used and any capability your environment lacks.

My startup idea, target buyers, market, and optional prices:
[Paste here]
```

## What you get

| Part | Output |
| --- | --- |
| Competitor research | Who serves the same buyer, how each product works, and where your startup could win or fall behind |
| Subagent debate | Independent opening arguments, cross-examination, votes, and evidence that would change each reviewer's mind |
| Buyer and pricing scenarios | Fictional buyer profiles with purchase context, price responses, objections, and feature feedback |
| First real test | A recruitable audience, a measurable outcome, and a rule for advancing or stopping |
| PDF scorecard | Seven ratings out of 10, each with a rationale and confidence level, after the buyer appendix |

The scorecard covers marketing difficulty, growth potential, success potential, customer demand, competitive differentiation, monetization potential, and execution feasibility. For marketing difficulty, **10 means hardest**. The other scores use **10 for strongest**. The report labels simulated answers and explains which findings come from sources or observed behavior.

## Use it in Codex

Once installed, invoke it by name.

```text
Use $startup-validation to evaluate a shift-swap app for independent cafés
in the U.S. Compare $19, $39, and $59 per location per month and give me
a PDF with the first real experiment I should run.
```

The included PDF renderer uses Python and ReportLab. The skill also describes how to use the agent's available PDF tooling while preserving the full report.

[Read the skill instructions](startup-validation/SKILL.md) · [Browse releases](https://github.com/The-Open-Source-Dev/startup-founder-skill/releases)
