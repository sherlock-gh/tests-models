# Findings: scored-20261202T1858 with shim reruns and Glimmer

Sources: `results/round-summary-scored-20261202T1858.md`, `results/round-summary-shim-reruns-20261216.md`, `results/round-summary-glimmer-20261219.md` (all script-generated), and the round page. Score = levels passed out of 16, three runs per task per model. A gap counts only if it is larger than both models' spreads (criterion 7). Inside a group, the order is by speed (tok/s) only.

Qwen4, inkling-2-mini and Qwen3.8-Flash-Next were rerun with thinking engaged, through the Ollama shim (owner decision, 2026-12-15). Those scores replace their first-round scores. The first-round rows stay on the page, labelled "thinking not engaged", and aren't ranked.

Muse Glimmer 1.5 was added later (scored 2026-12-19) on llama.cpp, because Ollama can't load it yet (owner decision, 2026-12-18). Its round had 91 passes, 5 model failures and 0 test faults.

## Planning

1. **Top group, in speed order:** Qwen4 (15, 15, 16; 73.2 tok/s), inkling-2-mini (14, 16, 15; 54.2), Qwen3.8-Flash-Next (16, 15, 16; 35.5), Qwen3.8-27B (15, 13, 16; 21.1), Glimmer (16, 16, 16; 19.0), gemma-4-31b (16, 16, 16; 18.0).
2. **Bottom group, in speed order:** KAT-Coder-V2.5 (11, 10, 9; 66.6), Laguna-S-2.1 (11, 8, 9; 45.4).

Every top-group model beats every bottom-group model by more than either spread.

## Coding

- **Top:** Qwen4 (15, 14, 15), Qwen3.8-27B (15, 16, 15) and Glimmer (14, 14, 15). They can't be told apart, so the order is speed: Qwen4, Qwen3.8-27B, Glimmer.
- **Bottom:** Laguna-S-2.1 (10, 10, 12), gemma-4-31b (10, 10, 11), KAT-Coder-V2.5 (11, 8, 9). The top three beat each of them by more than both spreads.
- **Unplaced:** inkling-2-mini (12, 12, 15) and Qwen3.8-Flash-Next (16, 12, 12). Their spreads (3 and 4) overlap both the top and the bottom, so they can't be separated from either.

The script's coding table puts all eight models in one group because these two models overlap both ends. Its speed-only Rank column (KAT second) is therefore not a score order. Use the pairwise gaps above.

## Do the two kinds of work agree?

Mostly, now that thinking is engaged.
- **Qwen4**, **Qwen3.8-27B** and **Glimmer** are at the top of both.
- **KAT-Coder-V2.5** and **Laguna-S-2.1** are at the bottom of both.
- **gemma-4-31b** disagrees: it is at the top of planning and the bottom of coding.
- **inkling-2-mini** and **Qwen3.8-Flash-Next** are at the top of planning and unplaced in coding.

## Effect of engaging thinking (the three shim reruns)

- **Planning:** Qwen4 went from 7, 8, 10 to 15, 15, 16, and Flash-Next from 8, 8, 9 to 16, 15, 16. Both moved from the bottom group to the top. inkling was already at the top (16, 16, 14).
- **Coding:** none of the three changed by more than its spread.
- **Cost:** the median time per coding level rose: Qwen4 from 49 s to 750 s, Flash-Next from 144 s to 438 s, inkling from 166 s to 435 s.

## Limits

- **Planning ladder ceiling:** six local models and both controls reach 16/16 on planning. The ladder can't separate the top group, so its order is by speed, not by score.
- **Excluded at the gate (owner decision 2026-11-28):** Devstral-Small-2 sent its write call as plain text, so it never ran. Mistral-Small-4 got the list reversal wrong all 5 times. They have no scores.
- **Controls (unranked):** Sonnet scored 16/16/16 on planning and 14/15/15 on coding. Terra scored 16/16/16 on both. Qwen4 and Qwen3.8-27B score with Sonnet on coding.
- **Different engines:** the three shim models ran on the Ollama shim, Glimmer on llama.cpp (64K context, reasoning effort low; its thinking can't be switched off), and the others on their first-round setups. Glimmer was scored 17 days after the first round. The setup used for each model is on the page.

## Practical pick

Qwen4 with thinking on. It is at the top of both kinds of work and is the fastest local model. Glimmer is the only other model at the top of both that takes less time per coding level (287 s median against Qwen4's 750 s and Qwen3.8-27B's 1327 s), but it decodes at 19 tok/s and runs outside inferctl for now.
