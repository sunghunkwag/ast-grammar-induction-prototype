"""Regenerate or check the public tables from the recorded prices and history."""
import json
from pathlib import Path

from compare import digest
from hiring.controls import check
from plasticity.history import FILES, RECEIPT, analyze, work
from plasticity.score import EXTRA, MENUS, PAIRS, PREFIX
from plasticity.screen import DEST
from plasticity.verify import verify


HOMES = ("Speech", "ECG", "EEG", "Weather", "Microscopy", "Astronomy",
         "Seismogram", "Satellite", "Multilingual text")
NAMES = {
    "pool": "Pool", "delayed": "Delayed AdaGrad", "fresh": "Fresh delayed AdaGrad",
    "neutral": "Neutral", "native": "Seven baselines", "base": "Reference",
    "full": "Expanded", "null": "Shuffled search", "uniform": "Uniform",
    "adaptive": "Online", "foreign": "Foreign", "shuffled": "Shuffled",
    "local_long": "Historical local", "freeze": "Freeze", "reset": "Reset",
}
for restriction in ("fresh", "neutral"):
    for key in MENUS:
        if key.startswith(restriction+"_"):
            NAMES[key] = restriction.title()+" · "+NAMES[key.removeprefix(restriction+"_")]


def table(lines, headings, rows):
    def row(cells):
        return "| " + " | ".join(map(str, cells)) + " |"

    lines.extend(["", row(headings), row(["---"]*len(headings))])
    for cells in rows:
        check(len(cells) == len(headings), "Malformed results table")
        lines.append(row(cells))


def bounds(low, high):
    return f"[{low:+.5f}, {high:+.5f}]"


def interval(record):
    return bounds(record["lower"], record["upper"])


def prefix_rows(p):
    for key in (*MENUS, "freeze", "reset"):
        yield [NAMES[key], *(f"{p[f'{key}_bpb{n}']:.5f}" for n in PREFIX)]


def contrasts(doc, mode):
    pooled = doc["pooled"]
    for a, b in PAIRS + (EXTRA if mode == "forward" else ()):
        key = f"{mode}_{a}_vs_{b}_pct"
        seeds = doc["paired_95"][key]
        yield [f"{NAMES[a]} vs {NAMES[b]}", f"{pooled[key]:+.5f}%", interval(seeds),
               interval(doc["grouped_95"][key]), bounds(*doc["omit_ranges"][key]),
               seeds["wins"], *([pooled[a+"_changed_"+b]] if mode == "forward" else [])]


def primary(doc, lines):
    p = doc["pooled"]
    lines.extend([
        "# Do transferred learning rates help?",
        "",
        f"**The [registered screen](../SCREEN.md) saved {p['opportunity_pct']:.5f}% "
        f"of the original charge and missed the 2% threshold.** The external judge saved "
        f"{p['gain_bits']:,.2f} bits on {p['paid_bits']:,.2f} charged bits. "
        f"The expanded search improved {p['improved']} of 144 queries with hindsight. "
        "The decision applies to these fixed choices on nine familiar homes.",
        "",
        "## Query losses after selection on earlier support",
        "",
        "Each entry is cumulative raw loss in bits per byte. Lower is better. The choice "
        "minimizes loss on a separate 200-byte support from the same home and stays fixed "
        "for the query. All private coefficients start at zero.",
        "",
        "The reference includes seven baselines, uniform rates and rates estimated online. "
        "The expanded search adds foreign rates learned from eight other homes. The shuffled "
        "search adds their permutation. Historical local uses 1,024 earlier bytes from the "
        "destination. Fresh restricts the baselines to a new local worker and a neutral "
        "forecast. Neutral uses only a starting probability of one half.",
        "",
        "Freeze and reset reuse the foreign choice. After 25 bytes, freeze stops coefficient "
        "updates and reset restores uniform multipliers while retaining the coefficients.",
    ])
    table(lines, ["Choice", "25 bytes", "100 bytes", "200 bytes"], prefix_rows(p))
    lines.extend([
        "",
        "## Savings at 200 bytes",
        "",
        "Positive savings favor the first choice. Percentages divide pooled savings by the "
        "original pool loss plus 5,504 program bits and 51,200 steps at 1/65,536 bit each "
        "per query. The screen gives fitting, search and new parameters for free.",
        "",
        "Intervals are two-sided 95% Student intervals on paired seed percentages or on "
        "eight means over seeds sharing donor segments. The omission range drops each "
        "destination once. Wins count positive seed differences out of 16. Changed counts "
        "query trajectories with at least one different prediction out of 144. "
        "These exploratory comparisons share data and have no multiplicity adjustment.",
    ])
    for mode, label in (("oracle", "Whole-query hindsight"), ("forward", "Selection on support")):
        lines.extend(["", "### "+label])
        headings = ["Comparison", "Saving", "Seed interval", "Panel interval", "Drop one home", "Wins"]
        if mode == "forward":
            headings.append("Changed")
        table(lines, headings, contrasts(doc, mode))
    lines.extend([
        "",
        "## Variation by home",
        "",
        "Opportunity is the hindsight gain of expanding the reference. The other columns "
        "use support choices. Foreign selections count queries out of 16 where the expanded "
        "search chose a foreign path.",
    ])
    rows = []
    for name, row in zip(HOMES, doc["homes"], strict=True):
        values = [f"{row[key+'_pct']:+.5f}%" for key in (
            "opportunity", "forward_full_vs_base", "forward_foreign_vs_adaptive",
            "forward_foreign_vs_local_long", "forward_foreign_vs_freeze", "forward_foreign_vs_reset")]
        rows.append([name, *values, row["full_foreign_selected"]])
    table(lines, ["Home", "Opportunity", "Expanded vs reference", "Foreign vs online",
                  "Foreign vs historical local", "Foreign vs freeze", "Foreign vs reset",
                  "Foreign selections"], rows)


def history_tables(history, lines):
    scores = analyze(history["records"])
    check(scores == history["summary"] and history["work"] == work(), "Changed history arithmetic")
    fixed, own = scores["fixed"], scores["selected"]
    check(all(a[:4] == b[:4] for a, b in zip(fixed["settings"], own["settings"], strict=True)),
          "Separate round tables required for differing transfer choices")
    check(not fixed["encouraging"] and not own["encouraging"], "History interpretation changed")
    lines.extend([
        "",
        "## Increasing the donor history",
        "",
        "The [history check](../HISTORY.md) starts from a neutral forecast. Each round adds "
        "256 earlier bytes from each of eight other homes. The fixed procedure holds the "
        "round-one rate and schedule chosen on each destination’s support. The separate "
        "procedure lets each round and control choose its own settings on that support. "
        "All nine homes kept the same transfer settings through all four rounds, so the "
        "transfer rows apply to both procedures.",
        "",
        "Each mean weights the three cumulative bits-per-byte rates equally. The second "
        "round had the lowest mean. The move to round three raised the cost even when any "
        "one home was omitted. Neither procedure met the positive, nonshrinking gain criterion.",
    ])
    cases = [(f"Round {i+1}", fixed, i) for i in range(4)]
    cases += [(f"{name} · {choice}", result, i)
              for choice, result in (("fixed", fixed), ("own", own))
              for i, name in ((4, "Uniform"), (5, "Online"))]
    table(lines, ["Setting", "25 bytes", "100 bytes", "200 bytes", "Mean"],
          ([label, *(f"{v:.6f}" for v in result["prefixes"][i]), f"{result['means'][i]:.6f}"]
           for label, result, i in cases))
    lines.extend([
        "",
        "### Changes in mean cost",
        "",
        "A positive number means the later round saved bits per byte. For controls, "
        "savings equal control cost minus round-four cost. Movement is the mean sum of "
        "absolute changes across the 64 multipliers. The omission range leaves one home out.",
    ])
    rows = []
    for label, result, i in cases[1:]:
        j = i-1
        change = f"Round {i} to {i+1}" if i <= 3 else f"Round 4 vs {label}"
        rows.append([change, f"{result['gains'][j]:+.6f}",
                     f"[{result['omit_min'][j]:+.6f}, {result['omit_max'][j]:+.6f}]",
                     f"{scores['movement_l1'][j]:.5f}" if i <= 3 else "—"])
    table(lines, ["Comparison", "Savings", "Drop one home", "Movement"], rows)
    lines.extend(["", "### Mean cost by home"])
    table(lines, ["Home", "R1", "R2", "R3", "R4", "Uniform fixed", "Online fixed",
                  "Uniform own", "Online own"],
          ([home, *(f"{result['homes'][w][i]:.5f}" for _, result, i in cases)]
           for w, home in enumerate(HOMES)))


def render(doc, history):
    lines = []
    check(doc["decision"] == "omit", "Screen interpretation changed")
    primary(doc, lines)
    history_tables(history, lines)
    extra = history["work"]
    lines.extend([
        "",
        "## Scope and work",
        "",
        "The original worker had earlier exposure to all nine homes. Each foreign fit "
        "excludes its destination. Repeated donor panels share destinations and data sources. "
        "The history check has one deterministic sequence per home, reuses the same query "
        "and increases historical work across rounds. Neither study establishes transfer "
        "to unseen kinds or sustained gains under matched compute.",
        "",
        f"The screen used {doc['steps_with_wake']:,} native steps including restart checks, "
        f"{doc['fits']:,} fits over {doc['fit_rows']:,} rows, and {doc['shadow_predictions']:,} "
        f"external predictions. It evaluated {doc['evaluated_coordinates']:,} coordinates with "
        f"{doc['enabled_coordinate_updates']:,} enabled updates. The sum of distinct "
        f"trajectories within fragments was {doc['distinct_within']:,}. "
        f"Execution took {doc['cpu_s']:.2f} CPU seconds and {doc['elapsed_s']:.2f} elapsed seconds.",
        "",
        f"The history check used {extra['covariance_rows']:,} covariance rows, "
        f"{extra['predictions']:,} predictions and {extra['coordinate_updates']:,} coordinate "
        f"updates. It checked {extra['archive_checks']:,} archived paths and took "
        f"{history['cpu_s']:.2f} CPU seconds and {history['elapsed_s']:.2f} elapsed seconds.",
        "",
        "[Study guide](../README.md) · [Screen results](summary.json) · "
        "[Path costs and digests](paths.npz) · [History results](history.json) · "
        "[Table generator](../report.py)",
    ])
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    screen = verify()
    history = json.loads(RECEIPT.read_text())
    check(history["files"] == {f: digest(Path(f)) for f in FILES}, "Changed history sources")
    text = render(screen, history)
    path = DEST/"RESULTS.md"
    if path.exists():
        check(path.read_text() == text, "Published tables differ")
    else:
        path.write_text(text)
