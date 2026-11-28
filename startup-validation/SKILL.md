---
name: startup-validation
description: Pressure-test a startup idea with competitor research, a subagent debate, fictional buyer profiles, pricing feedback, and a PDF ending with ratings out of 10. Use for evaluating demand, differentiation, monetization, and the first real test.
---

# Startup Validation

Deliver a decision, the reasoning behind it, and a PDF a founder can use to run a real experiment. Run a plain debate directly with subagents where available. Exclude `ceo-review` from this workflow.

## 1. Define what the buyer is choosing

- Restate the offer, target market, buying occasion, who uses it, who controls payment, current alternative (including doing nothing), and business model. For a marketplace, separate the sides. Continue with explicit assumptions when details are missing. Ask only when the answer would materially change the buyer, offer, or pricing test.
- Compare the same scope and billing terms across prices. Include a free or status-quo comparison. Treat changed benefits, billing frequency, and different payers as different offer tests. Make currency and billing interval explicit. For a free business, examine who pays the company and which event produces recognized revenue.
- Classify what is supplied or independently verified, assumed, or simulated. Verify consequential and changeable facts when tools allow. Public information can verify a competitor or program claim. Customer demand requires relevant buyer evidence.

## 2. Research competitors and alternatives

- Find the closest direct competitors and the alternatives this buyer actually uses. Check official product, pricing, and help pages. Where access permits, try the same buyer task on each public product and record what you observed. Check current availability and note the date and source links. Record self-reported numbers as claims and mark inaccessible or uncertain details. A landing page, waitlist, or stale listing alone does not establish an operating product.
- Compare how they work, whom they serve, how they acquire or charge customers where observable, and where they perform well or leave a gap. Evaluate the startup on the same buyer task. Name where competitors are ahead, any demonstrated startup advantage, and how the startup could do better. Treat proposed advantages as hypotheses and give each priority improvement a measurable benchmark or test. If no direct competitor is confirmed, describe the search limits and compare the status quo.

## 3. Run the debate

- Give available subagents independent roles with the same brief. Usually use a buyer advocate, a revenue skeptic, and a supply or execution reviewer. Match roles to the business and available slots. Ask each for an opening argument, hardest objection, evidence that would change their view, and vote.
- Exchange their strongest objections in a rebuttal round. Have reviewers address the disagreement before closing. Ask each to defend the strongest plausible case against their own position. Report substantive differences and limits of agreement, even if the votes align.
- Count only agents actually run. Mark each reviewer as a live AI subagent or simulated roleplay. If delegation is unavailable, label the arguments **Roleplayed debate — simulated** and use zero live subagents. Keep fictional buyer profiles separate from reviewers.

## 4. Simulate the buying decision

- Use distinct, relevant profiles with a concrete purchase situation, frequency, alternative and constraints. Include nonbuyers and edge cases such as infrequent use or limited budget approval. For B2B, model authority, existing contract and budget. For consumer products, choose useful shopping or usage attributes. Use occupation or geography to vary recruitment and context when relevant, without assigning willingness to pay from identity labels alone.
- Default to a manageable set of individually authored simulated profiles, around 18–30 if no count is requested. When the brief calls for hundreds or thousands, use a documented seeded rules model with deliberate variation. Honor the requested count where feasible, retain every row, and disclose the engine, seed, assumptions, and actual number of reviewers and profiles. An ID alone does not make two profiles distinct.
- Ask the same concrete question for each price. Each profile needs a yes, conditional, or no answer at each tested price, a reason, a counteroffer or condition, what to add, improve, and cut, and a preferred platform or purchase channel. When no paid price is in scope, use qualitative feedback. Show how a plausible change to the assumptions affects a seeded panel. Percentages describe only the fictional panel and never support a demand forecast.

## 5. Recommend the smallest real test

- Judge the idea independently of the simulated vote counts. Name the strongest case for it, the key business risk, and what could reverse the recommendation. For free products, deduct acquisition, operations, support, refunds and related costs from attributed or contracted revenue. Label sample arithmetic as illustrative.
- Propose one first test with a recruitable audience, a real task, a measurable outcome, and a predeclared advance or stop rule. For recurring offers, use actual charges and renewals when participants have a live offer and clear terms. Low-volume findings are directional. Keep commitments, outreach, spending and publishing inside the user's authorized scope.

## 6. Rate the startup and produce the PDF

- End the PDF **after the full profile appendix** with a scorecard. Rate marketing difficulty, growth potential, success potential, customer demand, competitive differentiation, monetization potential, and execution feasibility. Use integers from 0 to 10. For difficulty, 10 means hardest. For the other dimensions, 10 means strongest. Give each rating a brief evidence-based rationale and a confidence level. Explain success potential against the next concrete business milestone. Ratings are judgments subject to revision, with no conversion into a probability of success. Simulated votes cannot establish real demand or raise confidence on their own.

Read [Report input and rendering](references/report-input.md) and use the bundled helper, or an equivalent PDF workflow that preserves the same labels and every requested row. Include the verdict, competitor comparison, debate, sourced or observed evidence, simulated pricing and product feedback, the real experiment, the full profile appendix with identifiable row IDs, and the final scorecard.

Use visible **SIMULATED** labels in the pricing section and next to individual profile records. Describe evidence and limitations in the executive summary. Validate counts against the generated roster, reopen the PDF, check that the scorecard follows the last profile, and render representative pages for visual review. Link the PDF and state the actual count of live debaters and simulated buyers in the final response.
