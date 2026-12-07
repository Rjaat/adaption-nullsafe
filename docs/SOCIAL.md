# SOCIAL — launch posts

For the HackCulture weekly challenge: post from your own account, tag **@HackCulture**
and **@Adaption**, and link the model. Keep the build story concrete.

## X / Twitter (≤280 chars)

```text
Most extraction models guess. I fine-tuned Qwen3.5-4B to say "not stated" instead.

Contract clauses -> JSON, null when absent.
schema-valid 0.38 -> 1.00
hallucination 17% -> 10.5%

Open weights + data:
https://huggingface.co/RJaat/nullsafe-qwen3.5-4b

@Hack_Culture @adaption_ai #AdaptiveIntelligence
```

## LinkedIn

```text
Most AI extraction tools are optimised to always answer. In contract review that is
the wrong behaviour: a fabricated indemnity cap or a guessed governing law is worse
than saying "not stated".

I built NullSafe for the Adaptive Intelligence Challenge by Adaption and HackCulture.

What it is:
- Qwen3.5-4B fine-tuned on 1,003 contract rows
- extracts 12 clauses as a fixed JSON object
- returns null when a clause is absent, and quotes a verbatim span when it is present

How it was built:
- dataset from CUAD v1 (510 contracts), split by contract to prevent leakage
- 600 adversarial rows: unrelated-deal teasers and explicit negations
- SFT through Adaption AutoScientist (LoRA r=16, 1 epoch)
- one eval harness for base and tuned, including trap variants

Results on 53 held-out contracts:
- schema-valid: 0.377 -> 1.000
- presence F1: 0.552 -> 0.939
- hallucination on absent clauses: 17.0% -> 10.5%
- verbatim evidence support: 0.757 -> 0.984

The model finds more clauses and fabricates fewer of them.

Model: https://huggingface.co/RJaat/nullsafe-qwen3.5-4b
Dataset: https://huggingface.co/datasets/RJaat/nullsafe-contracts
Kaggle: https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b/PyTorch/pytorch
Code: https://github.com/Rjaat/adaption-nullsafe

Thanks to @Adaption and @HackCulture for the challenge and the credits.

#AdaptiveIntelligence #LLM #LegalTech #OpenSource #FineTuning #Qwen
```

## Posting checklist

- [ ] Tag @HackCulture and @Adaption (LinkedIn company pages; X handles `@Hack_Culture`, `@adaption_ai`)
- [ ] Include at least the HF model link
- [ ] Attach one image: the terminal demo or the results table
- [ ] Do not claim legal advice; say "research artifact / review aid"
- [ ] Post before the weekly cutoff if chasing the weekly prize
