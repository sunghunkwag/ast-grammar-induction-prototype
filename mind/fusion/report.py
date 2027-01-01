"""Render the whole-visit screening decision from authenticated receipts."""
from pathlib import Path
from fusion.screen import verify, GROUPS, DEST


def interval(x):
    return f'{x["mean"]:+.4f} [{x["lower"]:+.4f}, {x["upper"]:+.4f}]'


def render(d):
    o = d["overall"]
    verb = "passed" if d["eligible"] else "failed"
    lines = ["# Generating new combinations of lag addresses","",
             f'**The opportunity screen {verb}.** An ideal choice of one whole trajectory per home visit '
             f'saved {o["multi"]["ceiling_pct"]:.5f}% including the original charge. '
             f'The [registered cutoff](SCREEN.md) is 2%. The average unselected candidate saved '
             f'{o["multi"]["mean_pct"]:+.5f}%. No unseen data was used.',"",
             "The screen held each address bank to a whole 256-byte visit. All branches learned, "
             "mutated and accumulated private evidence independently. The original parent's 294,912 "
             "forecast pairs matched the hiring reference. Only the original parent continued. The first "
             "two visits contribute zero savings in every group. The other 112 visits compare 32 banks "
             "per group, with fallback to the original allowed for the ideal choice.","",
             "| Tap source | Ideal charged savings | Raw savings | Mean draw, charged | Mean seed ceiling [95% interval] |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for name in GROUPS:
        v = o[name]
        lines.append(f'| {name} | {v["ceiling_pct"]:+.4f}% | {v["raw_pct"]:+.4f}% | '
                     f'{v["mean_pct"]:+.4f}% | {interval(d["seed_pct"][name]["ceiling_pct"])} |')
    lines += ["","## Does pooled experience improve proposals?","",
              "Positive differences favor pooling. These are paired seed differences in percentage points "
              "on fixed home streams. There are 16 units of analysis. Candidate draws do not add independent data.",
              "","| Pooled minus control | Best in hindsight | Mean unselected draw |",
              "| --- | ---: | ---: |"]
    for name,v in d["multi_minus_control"].items():
        lines.append(f'| {name} | {interval(v["ceiling_pct"])} | {interval(v["mean_pct"])} |')
    v = d["novelty"]["multi"]
    lines += ["","## Scope and accounting","",
              f'The pooled bank produced {v["unique_banks"]:,} distinct bundles out of {112*32:,} '
              f'within visits after ignoring tap order. {v["new_conjunctions"]:,} of {v["conjunctions"]:,} '
              'multi-tap slots used a set absent from previous original birth banks and the current full parent. '
              'This is a structural check. Novelty alone does not imply usefulness. The screen cannot bound '
              'other synthesis distributions or a learner that generates a different next donor.',"",
              f'The diagnostic cost {d["steps"]:,} neuron steps, {d["cpu_seconds"]:.2f} CPU seconds and '
              f'{d["elapsed"]:.2f} elapsed seconds with four workers. Each hypothetical deployed branch pays '
              '1,536 program bits and 32,768 steps per visit. The ideal selector pays no search or sampler '
              'overhead. Exhaustive evaluation, lag estimation and judge I/O are included in measured time. '
              'The diagnostic stores two vectors of 64 doubles, 1,024 bytes, in addition to its temporary '
              'private buffer. No winner or hindsight table is given to a learner.',"",
              "The [summary](results/summary.json) has per-world results and the seed contrasts. Each row in "
              "[home.csv](results/home.csv) contains the full loss then 32 losses per group in table order. "
              "The [compressed initial addresses](results/addresses.gz) store 129 × 64 bytes per row.","",
              "## Reproduce","","From the mind directory on the [reference platform](../worlds/README.md), run", "",
              "```sh","python3 worlds/fetch.py","make test","make hiring-prove",
              "make -f fusion/Makefile build/fusion_screen","python3 -m fusion.screen","python3 -m fusion.report","```",""]
    return "\n".join(lines)


if __name__=="__main__":
    Path("fusion/README.md").write_text(render(verify()))
