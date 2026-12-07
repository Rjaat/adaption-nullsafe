# SOCIAL — launch posts

Post from your own account, tag **@HackCulture** and **@Adaption**, and link the model.
The weekly challenge counts building activity plus a LinkedIn post; the submission itself
is separate.

## X / Twitter (≤280 chars)

```text
Most extraction models are trained to always answer. I fine-tuned Qwen3.5-4B to say "not stated" instead.

Contract clauses -> JSON, null when absent.
schema-valid 0.38 -> 1.00
hallucination 17% -> 10.5%

Open weights + data:
https://huggingface.co/RJaat/nullsafe-qwen3.5-4b

@Hack_Culture @adaption_ai #AdaptiveIntelligence
```

## LinkedIn

```text
Most extraction models are trained to always answer. Ask for a clause that isn't there
and you get a plausible invention. In contract review that is the wrong failure: a
made-up liability cap is worse than "not stated".

I built NullSafe for the Adaptive Intelligence Challenge by Adaption and HackCulture.
It is Qwen3.5-4B fine-tuned on 1,003 contract rows to return a fixed 12-field JSON
object: a verbatim span when the clause is present, null when it is not.

The data is 510 CUAD contracts, split by contract title, plus 600 adversarial rows. The
traps mattered more than the clean rows. A teaser from an unrelated deal, or a sentence
saying a clause is absent, should not become evidence. Training ran through Adaption
AutoScientist (LoRA r=16, one epoch), and base and tuned were scored with the same
harness.

On 53 held-out contracts:
- schema-valid: 0.377 -> 1.000
- presence F1: 0.552 -> 0.939
- hallucination on absent clauses: 17.0% -> 10.5%
- verbatim evidence support: 0.757 -> 0.984

It finds more clauses and invents fewer. It is not perfect: an exclusion phrased in an
unusual way can still fool it, and that is the first thing I want to fix next.

Model: https://huggingface.co/RJaat/nullsafe-qwen3.5-4b
Dataset: https://huggingface.co/datasets/RJaat/nullsafe-contracts
Kaggle: https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b
Code: https://github.com/Rjaat/adaption-nullsafe

Thanks to @Adaption and @HackCulture for the challenge and the credits.

#AdaptiveIntelligence #LLM #LegalTech #OpenSource #FineTuning #Qwen
```

## Posting checklist

- [ ] Tag @HackCulture and @Adaption (LinkedIn pages; X handles `@Hack_Culture`, `@adaption_ai`)
- [ ] Include at least the HF model link
- [ ] Attach one image: the terminal demo or the results table
- [ ] Say "review aid / research artifact", not "legal advice"
- [ ] Post before the weekly cutoff if chasing the weekly prize
