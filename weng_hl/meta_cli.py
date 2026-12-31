"""CLI for persistent training, matched evaluation and fresh simulator runs."""

import json
from pathlib import Path

from .meta import Learner
from .index_policy import IndexLearner
from .meta_bench import benchmark, order_audit
from .meta_tasks import Domain


def add_arguments(parser):
    commands = parser.add_subparsers(dest="experiment", required=True)
    train = commands.add_parser("train", help="Train in table order and checkpoint after each block")
    train.add_argument("tables", type=Path, nargs="+")
    train.add_argument("--state", type=Path, required=True)
    train.add_argument("--resume", action="store_true")
    train.add_argument("--cycles", type=int, default=1)
    train.add_argument("--no-replay", action="store_true")
    train.add_argument("--average", action="store_true", help="Also keep a slow evaluation policy")
    orders = commands.add_parser("retention", help="Compare slow and fast policies across all six orders")
    orders.add_argument("tables", type=Path, nargs=3)
    orders.add_argument("--seed", type=int, default=65500)
    orders.add_argument("--repeats", type=int, default=8)
    orders.add_argument("--length", type=int, default=48)
    orders.add_argument("--probes", type=int, default=24)
    orders.add_argument("--workers", type=int, default=2)
    orders.add_argument("--output", type=Path, required=True)
    bench = commands.add_parser("benchmark", help="Test both transfer directions and retention")
    bench.add_argument("tables", type=Path, nargs="+")
    bench.add_argument("--probes", type=int, default=16)
    bench.add_argument("--adaptation", type=int, default=16)
    bench.add_argument("--length", type=int, default=48)
    live = commands.add_parser("live", help="Train on one source and act in a different simulator")
    live.add_argument("table", type=Path)
    live.add_argument("--target", choices=["unitree", "go"], required=True)
    live.add_argument("--upstream", type=Path, required=True)
    live.add_argument("--first-seed", type=int, required=True)
    live.add_argument("--pairs", type=int, default=4, help="Go color pairs per training seed")
    online = commands.add_parser("online", help="Continue a checkpoint with live feedback")
    online.add_argument("--target", choices=["go", "unitree"], required=True)
    online.add_argument("--upstream", type=Path, required=True)
    online.add_argument("--state", type=Path, required=True)
    online.add_argument("--resume", action="store_true")
    online.add_argument("--first-seed", type=int, required=True, help="Game ID or 16-drop block ID")
    online.add_argument("--episodes", type=int, required=True)
    online.add_argument("--output", type=Path, required=True)
    for cmd in (train, online):
        cmd.add_argument("--restore-domain", action="store_true",
                         help="Warm-start v2 updates from the last visit to a known domain")
    for cmd in (train, online, live):
        cmd.add_argument("--index", action="store_true", help="Use the finite-horizon v2 procedure")
    for cmd in (bench, live):
        cmd.add_argument("--workers", type=int, default=2)
        cmd.add_argument("--repeats", type=int, default=8)
    for cmd in (train, bench, live):
        cmd.add_argument("--seed", type=int, default=61230)
        cmd.add_argument("--episodes", type=int, default=96)
        cmd.add_argument("--output", type=Path, required=True)


def train(args, domains):
    if args.episodes <= 0 or args.cycles <= 0:
        raise ValueError("Expected positive episode and cycle counts")
    if args.state.exists() and not args.resume:
        raise FileExistsError("Existing learner state. Use --resume to continue training.")
    if args.index and args.average:
        raise ValueError("--average applies to the v1 learner")
    factory = IndexLearner if args.index else Learner
    model = factory.load(args.state) if args.resume else factory()
    if args.average and model.slow is None:
        model.slow = model.weights.copy()
    names = {d.name for d in domains}
    if len(names) != len(domains):
        raise ValueError("Use --cycles to repeat a sequence")
    for d in domains:
        d.bind(model)
    stages = []
    for d in domains * args.cycles:
        if args.restore_domain and d.name in model.protected:
            model.restore_domain(d.name)
        curve = d.teach(model, args.seed, args.episodes, replay=not args.no_replay)
        if args.index:
            model.consolidate(d.name)
        model.save(args.state)
        restored = factory.load(args.state)
        if restored != model:
            raise RuntimeError("Checkpoint mismatch")
        model = restored
        stages.append(dict(trained=d.name, episodes=dict(model.counts), updates=model.updates,
                           train_curve=curve, audit={t.name: t.audit(model, args.seed, 16)
                                                    for t in domains}))
        if args.index:
            stages[-1]["recalled"] = {t.name: t.audit(model.recall(t.name), args.seed, 16)
                                       for t in domains if t.name in model.protected}
    return dict(domains=[d.info() for d in domains], seed=args.seed, replay=not args.no_replay,
                stages=stages, weights=model.weights)


def run(args):
    tables = [args.table] if args.experiment == "live" else getattr(args, "tables", [])
    outputs = [args.output] + ([args.state] if hasattr(args, "state") else [])
    paths = [p.resolve() for p in tables + outputs]
    if len(set(paths)) != len(paths):
        raise ValueError("Inputs, report and checkpoint must have distinct paths")
    if getattr(args, "restore_domain", False) and not args.index:
        raise ValueError("--restore-domain requires --index")
    domains = [Domain.read(p) for p in tables]
    if args.experiment == "online":
        from .meta_rollout import online
        if args.state.exists() and not args.resume:
            raise FileExistsError("Existing learner state. Use --resume to continue training.")
        factory = IndexLearner if args.index else Learner
        model = factory.load(args.state) if args.resume else factory()
        if args.restore_domain and args.target in model.protected:
            model.restore_domain(args.target)
        result = online(model, args.target, args.upstream, args.first_seed, args.episodes, args.state)
        print("Lifetime training episodes", model.counts)
    elif args.experiment == "train":
        result = train(args, domains)
        print("Lifetime training episodes", result["stages"][-1]["episodes"])
    elif args.experiment == "retention":
        result = order_audit(domains, args.seed, args.repeats, args.length, args.probes, args.workers)
        print("Retention", result["summary"])
    elif args.experiment == "benchmark":
        result = benchmark(domains, args.seed, args.repeats, args.episodes, args.probes,
                           args.adaptation, args.length, args.workers)
        for name, scores in result["summary"]["transfer"].items():
            print(name, scores["zero"]["means"])
    else:
        from .meta_rollout import rollout
        result = rollout(domains[0], args.target, args.upstream, args.seed, args.first_seed,
                         args.repeats, args.episodes, args.workers, args.pairs, args.index)
        for key, info in result["audit"].items():
            if key != "rows":
                print(key, info)
    args.output.parent.mkdir(exist_ok=True, parents=True)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
