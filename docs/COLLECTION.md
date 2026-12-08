# Visualize Collection — storyboard

> **Status:** Collections was not visible on the account on launch day (staged rollout).
> Don't block the submission on it. If it appears, use this plan. If it doesn't, the same
> charts are in `results/charts/`, and Adaption's Visualize Data chat can still produce the
> dataset null-rate chart via its "compare null-field rates" option.

Adaption's judging criteria include use of **Visualize**. A published collection is the
clearest artifact for that: one public link with the dataset and run evidence, arranged as
a story rather than a wall of numbers.

The collection itself has to be created in the Adaption app (there is no public API for
it). This file is the plan and the captions.

## Panel order

**1. Title**
> NullSafe — contract extraction that abstains
>
> 12 fields. A verbatim span when the clause is present, `null` when it isn't.

**2. Why absence is the hard part**
Chart: `results/charts/field_null_rates.png`
> In this corpus, 77–78% of contracts have no non-compete, no notice period and no
> uncapped liability. A model that guesses those is not being helpful; it is inventing
> terms. That is the failure this project targets.

**3. What the dataset looks like**
Chart: dataset composition (Adaption-native, or a simple bar: 403 base / 401 teaser / 199
negation).
> About 60% of the rows are traps. Teaser rows append a summary of an unrelated deal;
> negation rows say a clause is absent. The gold labels do not change.

**4. Training**
Chart: `results/charts/training_loss.png`
> Qwen3.5-4B, LoRA r=16, one epoch, 34 steps. Loss 0.112 → 0.038. Low loss on 403
> contracts is also a warning, so the next panels are all held-out.

**5. Base vs tuned**
Chart: `results/charts/headline_metrics.png`
> 53 held-out contracts. Schema-validity 0.377 → 1.000. Presence F1 0.552 → 0.939.
> Hallucination on absent clauses 0.170 → 0.105. Verbatim evidence 0.757 → 0.984.

**6. Traps**
Chart: `results/charts/trap_metrics.png`
> Same comparison with distractor text appended. Schema 0.368 → 0.985; hallucination
> 0.194 → 0.108. The behaviour is not just a formatting trick.

**7. What still breaks**
No chart. One sentence and the sample contract.
> An exclusion phrased in an unusual way can still fool it. In testing, the same
> non-compete wording returned both `null` and the quoted sentence across runs. That
> instability is the next thing to fix.

**8. Links**
> Model: https://huggingface.co/RJaat/nullsafe-qwen3.5-4b
> Dataset: https://huggingface.co/datasets/RJaat/nullsafe-contracts
> Kaggle: https://www.kaggle.com/models/meraaz/nullsafe-qwen3-5-4b
> Code: https://github.com/Rjaat/adaption-nullsafe

## How to create it

1. Open the Adaption app → **Visualize** → **Collections** → new collection.
2. Add the run `31d150c1-f60e-48b9-a0ea-a4626c609c38` and the dataset
   `bc6b9df4-2526-4e34-8fc5-9a17cae650f7`.
3. Add the Adaption-recommended charts first: training loss, training win rate, dataset
   quality. These are generated from the run and need no upload.
4. Add custom charts from `results/charts/` if the collection accepts images.
5. Arrange in the order above and paste the captions.
6. Publish the collection and copy the public link.
7. Add the link to `docs/SUBMISSION.md`, `README.md`, `STATE.md`, and the LinkedIn post.

## Caption rule

Keep every caption to one claim plus one number. If a panel cannot support both, drop it.
The collection is more convincing with six honest panels than twelve decorative ones.
