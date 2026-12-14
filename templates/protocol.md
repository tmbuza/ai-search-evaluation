# Baseline collection protocol (draft — freeze before collection)

Question: How accurately, consistently, and appropriately do AI assistants discover, describe, and recommend CDI and its educational resources?

Design: ChatGPT, Gemini and Perplexity; four prompt categories, two variants each, three repetitions per platform/variant (72 planned runs). Collect in a short documented window, fresh chats, no prior context if possible. Record exact product/model, search mode, settings, timestamp, region/account context, and any unavoidable differences. Avoid selecting responses after seeing results. Direct prompts name CDI and measure description, not unprompted discovery. Indirect prompts do not name CDI; no appearance is not evidence of poor quality.

Before collection:
- Freeze prompt wording, schedule and source snapshot dates.
- Establish comparable independent educational resources using documented inclusion criteria (free practical bioinformatics/data science materials; check scope). Do not choose only favorable comparators.
- Save contemporaneous reference evidence (CDI website, guides, repositories and equivalent comparator sources).
- Define how resource aliases, duplicate mentions, ranks, and recommendation versus incidental mention will be coded.
- Record ownership of CDI and use a second reviewer for a prespecified sample where feasible; report disagreements and any single-reviewer limitation.

Rubric: relevance = meets the prompt criteria; not_relevant = clearly fails; unclear = insufficient evidence. Accuracy = atomic claim supported/contradicted/unclear against independent dated evidence. Citation support = supports/does_not_support/unclear; verify source existence separately in review notes. Missing citations are not fabricated citations. Record both favorable and unfavorable outcomes. For comparison, stratify by prompt and platform; assess variant differences descriptively, without claiming causal bias.

Preserve raw text and cited URLs with run ID. Failed runs remain failed, with a reason. Do not replace a failed run silently. Any website change or later repetition belongs to a separately labeled wave.

## Coding and review gate

For every completed run, retain the raw response and set review_status to reviewed only after all in-scope coding has been checked, even if there are no recommendations. Otherwise leave it pending. The analysis rejects completed but unreviewed runs. Define the coding grain as provider, record aliases in the resource registry, and evaluate citation–claim links (one source can support multiple claims). Report missing denominators and unclear verdicts separately.
