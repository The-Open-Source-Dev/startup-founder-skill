# Report input and rendering

Create a UTF-8 JSON brief and run:

```text
python scripts/render_report.py brief.json report.pdf
```

Run the helper from this skill directory or use the full path to `scripts/render_report.py`. Use a Python environment with ReportLab, such as the host's workspace runtime or an existing virtual environment. The helper writes the named PDF and rejects incomplete or inconsistent input before rendering. The host's PDF tooling can also produce the report with the same evidence labels and count checks. For languages beyond the glyph coverage of the bundled font, choose a PDF route with a font that covers the report language.

## Common fields

| Field | Format |
| --- | --- |
| `title`, `brief`, `market`, `decision` | Nonempty strings. The brief specifies the offer, buyer, alternative, and revenue mechanism. The decision addresses the idea and gives a reason. |
| `currency`, `billing_unit`, `prices` | Currency code such as USD, billing unit such as month, purchase, or location per year, and distinct positive numeric prices in ascending order with up to two decimal places. Compare free or status quo in the brief. If the requested offer has no price test, use an empty list and authored profiles with qualitative pricing feedback. |
| `debate` | Provide `disagreement` and a `roles` list. Each reviewer has an `origin` of `live_subagent` or `roleplay`, a distinct `role`, plus `opening`, `rebuttal`, `vote`, and `change_mind`. Use the origin that matches what occurred. |
| `evidence` | Array of records with `kind` (`supplied`, `verified`, or `observed`), `label`, `finding`, and optional `url`. `verified` requires an HTTP(S) source. `observed` means an actual outcome, with the event and collection context in the finding. Empty is valid. Omit personal details. |
| `assumptions` | Nonempty string array. Include target and competitive assumptions, limits on evidence, and the rationale behind panel composition. |
| `method_notes` | String explaining profile construction and how votes should be read. For the rules model, document why its invented inputs are plausible scenarios and where stronger assumptions come from. |
| `tests` | One or more objects with `title`, `method`, `advance`, and `stop`. Define the metric denominator and observation window in the method. Distinguish demand from attribution, cost, or renewal. |
| `expected_profiles` | Positive integer. Match the requested count or explicitly explain any shortfall in the brief and final response. |
| `competition` | Object with `checked_on` (ISO date), `scope` (buyer task, market, and research limits), `alternatives` (array below), `position` (where the startup leads or trails and which advantages are hypotheses), and `improvement` (priority improvements and measurable benchmarks). An empty alternatives array is valid when scope explains the gap and position addresses the status quo. |
| `ratings` | Array of objects with `category`, integer `score` from 0 to 10, `confidence` (`low`, `medium`, or `high`), and `rationale`. Required categories are Marketing difficulty, Growth potential, Success potential, Customer demand, Competitive differentiation, Monetization potential, and Execution feasibility. Extra categories are allowed. Use 10 for greatest marketing difficulty and strongest potential or feasibility. Tie success potential to a business milestone. |

Each item in `competition.alternatives` has `name`, `status`, `workflow`, `business_model`, `strength`, `gap`, and `sources` (array of HTTP(S) URLs). Qualify claims where the workflow or business model is uncertain. A source-free entry is reserved for the status quo, a supplied alternative, or an unverified lead described as such. The comparison and scorecard fields are required for new reports. The renderer also accepts older briefs that omit both.

## Choose one panel input

**Individually authored.** Provide `profiles` as an array. Every record has a unique `id` and nonempty `role`, `situation`, `reason`, `alternative`, `add`, `improve`, `cut`, and `platform`. The `answers` list has one lowercase `yes`, `conditional`, or `no` for each price in order. State the condition in the reason or alternative. Record distinct circumstances instead of cloning responses. Add relevant context to the situation such as who controls the budget, frequency, the free alternative, or availability.

**Seeded rules model.** Provide `simulation` with integer `seed` and `cohorts`. Each cohort has a `role`, positive integer `count`, and nonempty string arrays `situations`, `add`, `improve`, `cut`, and `platform`. A situation should describe the buying occasion and a competing option. Include numeric nonnegative ranges `value_range`, `friction_range`, and `budget_range`, each with two ascending endpoints in the same currency per billing unit. Use `value_range` for benefit *above the existing alternative* and `friction_range` for effort, switching cost, or recurring-bill resistance. Use `budget_range` for approved spending. Mix meaningful situation and feedback choices within cohorts. Values are assumed distributions, with uniform draws within each range. The helper caps the positive net value at budget, rounds to two decimals, and marks each price yes or no by that ceiling. It compares 0.75x, 1x, and 1.25x assumed incremental benefit using the same draws. For conditional or negotiated responses more nuanced than the ceiling, use authored profiles.

## Verify the result

- Check price labels, competitor source links, appendix labels, and score meanings on rendered pages. The scorecard belongs after the full appendix. The helper uses ReportLab's Vera fonts.
- Confirm the expected count, unique profile IDs, distinct response content, exact price tally, and one or more real experiments. The helper checks inputs and calculates its own tallies before writing the PDF. Use the host PDF renderer and text extraction to check the written file.
- Keep sample data and drafts out of final deliverables. Supply the finished PDF, its actual counts, and the first real test. A simulated yes never counts as a paid start, and a public listing never establishes customer demand.
