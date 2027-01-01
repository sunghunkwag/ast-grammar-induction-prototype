# Causal hiring · registered development experiment

## Hypothesis and stopping rule

A single rule learned from the consequences of hiring can predict, from the current learned voices, which voters will help in the next world. The earlier 24.1724% charged ceiling allowed the judge to see the outcome and select one voter per bit. It is a fixed-trajectory hindsight ceiling. It is neither a target nor available training information. This study begins at revision 8c602ee. Freeze the design before scoring. Run all seeds once, publish adverse results and stop at a failed development gate. Do not open the 12 exam or 12 replication kinds on a failure. A development pass only qualifies the design for preregistering an independent exam.

## Intervention

Freeze all version 1 neurons, voice learning, proposals, address distribution (including its parity bias), private histories, local feedback and Brier weights. The old prediction remains the reference for the old updates. Only the final mixture changes. No global error flows into the network.

Initialize a shared four-by-four real matrix M to zero. For each resident's current learned voice v, normalize x = v / sqrt(1 + v.v). Multiply the causal version 1 hiring weight by exp(xᵀ M x) and normalize across residents to obtain a. Predict p = sum(a_i p_i). Quantize as in version 1. Only after scoring and reveal of bit y, add the following local mixture log-likelihood gradient to M.

    (1/16) sum_i a_i (p_i - p) (y - p) / (p (1-p)) x_i x_iᵀ

Clip entries to [−2, 2]. The sign-invariant quadratic permits context-dependent confidence without assigning a voter ID, a kind label or a semantic feature. A single matrix accumulates across donors. There is no copying of donor memory cells, histories, decoders or individual vote weights into new neurons. Transferring a learned scoring function is an explicit extension of address-only transfer. Its 512 bits must be accounted for. The learner cannot read any file or network or see an unrevealed input.

## Matched design

Use the same nine donor streams and six **development** newcomers from the pinned original manifest, seeds 1–16, width eight, no tuning. All are already public. Generations 1–4 each add the next 256 bytes per donor in ascending order without resetting the donor. At each checkpoint fork isolated, identically seeded newcomers on the same first 200 bytes of each target. No target state or feedback returns to the donor or any other target. Keep cumulative fresh losses at 25, 100 and 200 bytes.

| Arm | Birth and update |
| --- | --- |
| full | Both address programs and learned M, updated on target |
| legacy | Same addresses, original Brier mixture, compute the new rule in shadow |
| local | Same addresses, M starts at zero and learns on target |
| frozen | Same addresses and M, compute and discard target updates to M |
| rule_only | Inherited M, no imported address program |
| cold | No address import, zero M, same upstream training budget discarded |
| solo | No donor experience, zero M, reallocate every historical step to causal target replay |

All forks share the same measured donor history. The frozen and legacy paths still execute the matrix calculations. Every target bit consumes 16 neuron steps plus one routing pass and update over eight voters. Each arm is allocated 128 × (2304 × generation + 200) neuron steps through 200 fresh bytes per birth. Solo spends the historical portion on 24 replay blocks. After each 8 fresh bytes except the last, replay 96 × generation bytes from the cyclic suffix of the prefix already revealed, ending at the current boundary as in the earlier reallocation study. Count replay ticks but score each fresh bit once. Match budgets at 200 bytes. Shorter checkpoints measure adaptation to fresh samples, with solo spending its budget gradually.

Report fresh log loss in bits per byte. Charge 1/65536 bit per neuron step and 1,536 program bits per target in the matched comparison, including a common 512-bit routing allocation. Report the less favorable economics as well, removing the dormant allocation for the original learner and allocating donor program costs over six recipients. Count actual donor training only once in the measured work ledger, count all evaluation, shadow and replay work, and time the judge plus workers. The budget controls executed learner operations. Do not claim equal host timings.

## Decisions

Within each seed, average cumulative fresh bits per byte at 25, 100 and 200 equally, then average the six kinds equally. This is learning cost. For each arm report the three consecutive reductions in learning cost and the overall change, with matched differences for full versus legacy. Separately compare each ablation against full at 200 bytes. Report all paired differences and two-sided 95% Student intervals over 16 seed means conditional on these fixed files. Individual kinds are descriptive. Do not select the best generation or seed.

The development wall requires all three gains to be strictly positive and nonshrinking within the same 12 or more seeds, nonshrinking aggregate gains with positive lower bounds for all three, and positive lower bounds for generation 4 savings at 200 bytes versus legacy, local, cold and solo. A single pooled win or improvement at home is insufficient. A pass would still need the original two independent sealed panels and full accounting before any leap claim.

Before running, verify causal prefix invariance including the first differing bit, no-op rejection, exact snapshot continuation, no future replay, unchanged legacy results, nontrivial learned updates and frozen controls. Validate every budget and all original generation 1–2 target legacy losses. Keep the version 1 live-state branch and original evidence intact. Use separate local seed checkpoints and publish the compact final research state with the results. No merge.
