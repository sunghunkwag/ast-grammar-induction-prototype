# Development checks beyond the paired study

**The whole-bundle inheritance rule failed the 2% screen.** With all outcomes known and free choice among every earlier donor or an empty birth, aggregate charged loss fell just **1.0557%**. Raw loss fell 1.7202%. The mean across seed percentages was 1.0519% with paired 95% interval [0.8203%, 1.2834%]. These are ceilings on selecting a single previously exported bundle at birth along fixed home trajectories. They give no estimate for recombining individual neurons. This rule was left out.

The best possible foreign savings in the first home pass reached at most 13,749.34 bits, even granting one parent the ability to eliminate all raw loss outside its own world. An additional dense resident would need at least 16,512 bits upfront at one bit per allocated bit. None of the 16 seeds could pay. This excludes that upfront price at this horizon. It leaves longer lives and incremental storage open.

The [registered check](../FOREIGN.md) required 720 trajectories, 23,592,960 steps, 41.08 CPU seconds and 59.46 elapsed seconds. Ordinary shared and empty scores matched all 144 observations each. All 16 ordinary end states matched. See [measurements](foreign.csv) and [totals](foreign.json).

## What remains possible

On the same nine homes, a free selector that sees each true next bit and then picks the best current individual prediction reduces charged loss by 24.1724%. This diagnostic keeps the trajectory fixed. No real learner has access to that signal in time. The next useful question is how much of this gap a causal, locally learned hiring rule could capture after its costs. The diagnostic produced [144 losses and 16 state digests](oracle.json) with [exact agreement](oracle-verified.json) on the ordinary path.

## One lifetime across 24 kinds

The selected shared seed completed two rounds of 24 visits with no rewind. Its private histories and unfinished trials survived process boundaries. The continuation added 24,576 bytes and 3,145,728 neuron steps. Including its donor history the final state had observed 233,472 bits. The rounds cost 8.3540 and 8.2616 charged bits per byte on **different** data. This is a continuity check. It cannot measure retention or learning progress on matched inputs.

See [48 visits](lifetime.csv), [checksums and totals](lifetime.json) and [the second remote restore](continued-wake.json). The serialized mind took 3,258,032 bytes. Its compressed envelope with experiment records took 193,807 bytes. Two independent continuations produced the same next 512 probabilities and identical updated states. A separate [reconstruction from birth](from-birth.json) used no checkpoint bytes and a single uninterrupted process. All 48 losses and state digests matched the original process-per-visit run. This check used 3,735,552 steps, 6.55 CPU seconds and 10.98 elapsed seconds.

## Throughput

On 65,536 speech bytes the final single-threaded kernel completed a median of 13.40 million neuron steps per CPU second and 10.54 million per elapsed second. Each resident and challenger counts separately. One of three passes fell below 10 million by both measures. These [timings](rate.json) exclude external scoring. The [judge throughput check](controls.json) measured a median 27,727 input bits per elapsed second on three 2,048-byte speech prefixes. The [three-arm study](RESULTS.md) processed 18,814 input bits per elapsed second including process startup and snapshot transfers. Both input rates measure a different unit from the kernel rate.

## Search limitation discovered during review

The version 1 address mutation in [mind.c](../core/mind.c) uses the same random bit to choose the range and the parity of the lag. The long branch can only propose even offsets. The short branch can only propose odd offsets from 1 through 11. Thus a single tap mutation cannot introduce odd offsets from 13 through 63. The lottery control has a different initialization distribution. No change was made to the measured code or saved state. This is a plausible constraint on search. Its effect on transfer has not been established.
