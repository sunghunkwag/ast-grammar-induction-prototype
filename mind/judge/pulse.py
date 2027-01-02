"""Integer movement filters for the preregistered home-only Pulse screen."""
import numpy as np

from hiring.controls import check


WIDTHS = (2, 3, 4)
CONTROLS = ("shuffled", "independent", "reset", "pooled", "shared")


def _bits(y):
    a = np.asarray(y)
    check(a.ndim == 1 and 1 <= len(a) <= 1600 and a.dtype.kind in "biu"
          and ((a == 0) | (a == 1)).all(), "Expected a bounded raw bit history")
    return a.astype(np.int64, copy=False)


def _symbols(y, w):
    """The last row may contain padding. Only disclosed prefixes are observable."""
    n = (len(y)+4*w-1)//(4*w)
    bits = np.zeros(n*4*w, np.int64)
    bits[:len(y)] = y
    return bits.reshape(n, 4, w) @ (1 << np.arange(w-1, -1, -1))


def _previous(x):
    previous = np.zeros_like(x)
    previous[1:] = x[:-1]
    return previous


def _events(x, k):
    """Statistics of complete blocks only, with proxy labels for fitting."""
    delta = (x-_previous(x)) % k
    high = (4*np.minimum(delta, k-delta) >= k).sum(axis=1) >= 2
    state = high[:, None] == np.arange(2)
    hits = delta[..., None] == np.arange(k)
    return state, state[:, :, None, None] & hits[:, None]


def train(y):
    """Summable counts for one history with no transitions across its boundaries."""
    y = _bits(y)
    counts = np.zeros((3, 2, 6, 16), np.int64)
    for i, w in enumerate(WIDTHS):
        k = 1 << w
        x = _symbols(y, w)[:len(y)//(4*w)]
        state, events = _events(x, k)
        counts[i, :, :4, :k] = events.sum(axis=0)
        shuffled = np.concatenate([state[::2], state[1::2]])
        for j, order in enumerate((state, shuffled), 4):
            counts[i, :, j, :2] = (order[:-1, :, None] & order[1:, None, :]).sum(axis=0)
    return counts


def _units(weights):
    """Reserve one per entry, then award spare units by remainder and row order."""
    n = weights.shape[-1]
    base, rem = np.divmod((64-n)*weights, weights.sum(axis=-1, keepdims=True))
    left = (64-n) - base.sum(axis=-1, keepdims=True)
    rank = (-rem).argsort(axis=-1, kind="stable").argsort(axis=-1)
    return 1 + base + (rank < left)


def _table(a, rows):
    a = np.asarray(a)
    check(a.ndim == 5 and a.shape[1:] == (3, 2, rows, 16) and len(a) > 0
          and a.dtype.kind in "iu" and ((a >= 0) & (a <= 1 << 30)).all(),
          "Invalid Pulse table")
    a = a.astype(np.int64, copy=False)
    for i, w in enumerate(WIDTHS):
        check(not a[:, i, :, :4, 1 << w:].any() and not a[:, i, :, 4:, 2:].any(),
              "Nonzero Pulse padding")
        if rows == 5:
            check((a[:, i].sum(axis=-1) == 64).all()
                  and (a[:, i, :, :4, :1 << w] > 0).all()
                  and (a[:, i, :, 4, :2] > 0).all(), "Invalid Pulse normalization")
    return a


def fit(stats):
    """Quantize each fit independently, after aggregating historical counts."""
    a = _table(stats, 6)
    laws = np.zeros((len(a), 3, 2, 5, 16), np.int64)
    for i, w in enumerate(WIDTHS):
        k = 1 << w
        laws[:, i, :, :4, :k] = _units(1 + a[:, i, :, :4, :k])
    laws[:, :, :, 4, :2] = _units(1 + a[:, :, :, 4, :2])
    return laws


def transform(stats, laws, mode):
    """Refit just the affected rows. Independent alters filtering only."""
    a = _table(stats, 6)
    result = _table(laws, 5).copy()
    check(len(a) == len(result) and mode in CONTROLS, "Invalid Pulse intervention")
    if mode == "shuffled":
        result[:, :, :, 4, :2] = _units(1 + a[:, :, :, 5, :2])
    if mode == "reset":
        visits = a[:, :, :, 0].sum(axis=-1)
        result[:, :, :, 4, :2] = _units(1 + visits)[:, :, None, :]
    if mode in ("pooled", "shared"):
        for i, w in enumerate(WIDTHS):
            k = 1 << w
            counts = a[:, i, :, :4, :k].sum(axis=1 if mode == "pooled" else 2, keepdims=True)
            result[:, i, :, :4, :k] = _units(1 + counts)
        if mode == "pooled":
            result[:, :, :, 4, :2] = 32
    return result


def _prefix_counts(events):
    """Exclusive counts for each entry in the sequence plus the next one."""
    a = np.zeros((len(events)+1, *events.shape[1:]), np.int64)
    events.cumsum(axis=0, out=a[1:])
    return a


def _private(x, k):
    """Rows before each block for Replay, Fixed, Scratch, Tied and Level."""
    state, events = _events(x[:-1], k)
    movements = _prefix_counts(events)
    e = np.empty((len(x), 5, 2, 4, k), np.int64)
    # Only the high transition column is needed for filtering.
    t = np.full((len(x), 5, 2), 32, np.int64)
    e[:, 0] = _units(1 + movements)
    transitions = state[:-1, :, None] & state[1:, None, :]
    if len(x) > 1:
        t[1:, 0] = _units(1 + _prefix_counts(transitions))[..., 1]
    d = np.arange(k)
    e[:, 1, 0] = _units(1 << (k//2-np.minimum(d, k-d)))
    e[:, 1, 1] = 64//k
    t[:, 1] = [8, 56]
    pooled = movements.sum(axis=1, keepdims=True)
    e[:, 2] = _units(1 + pooled)
    e[:, 3] = _units(1 + pooled.sum(axis=2, keepdims=True))
    levels = _prefix_counts(x[:-1, :, None] == d)
    e[:, 4] = _units(1 + levels)[:, None]
    return e, t


def _filter(observed, transition, independent):
    """State weights entering each symbol, before seeing any bits of that symbol."""
    n, policies = observed.shape[:2]
    # For independent states each coordinate advances with its own observation.
    likelihood = observed if independent else observed.prod(axis=3, keepdims=True)
    high = np.empty((n, policies, likelihood.shape[3]), np.int64)
    high[0] = 512
    t = np.broadcast_to(transition, (n, policies, 2))
    for b in range(n-1):
        low_mass = (1024-high[b])*likelihood[b, :, 0]
        high_mass = high[b]*likelihood[b, :, 1]
        total = low_mass + high_mass
        num = 16*(low_mass*t[b, :, 0, None] + high_mass*t[b, :, 1, None])
        high[b+1] = (num + total//2)//total
    joint = np.stack([1024-high, high], axis=2)
    if independent:
        return joint
    # Evidence from completed symbols in the same block updates the shared state.
    factors = np.ones_like(observed)
    observed[..., :-1].cumprod(axis=-1, out=factors[..., 1:])
    return joint*factors


def _width(y, w, laws=None, independent=False):
    x = _symbols(y, w)
    k = 1 << w
    previous = _previous(x)[:, None, :]
    if laws is None:
        emission, transition = _private(x, k)
        previous = np.repeat(previous, 5, axis=1)
        previous[:, 4] = 0  # Level models values directly.
    else:
        emission = laws[None, :, :, :4, :k]
        transition = laws[None, :, :, 4, 1]
    # Convert movements into distributions on raw symbols. The only full
    # symbol likelihoods used by _filter are those preceding the issue point.
    idx = (np.arange(k)-previous[:, :, None, :, None]) % k
    raw = np.take_along_axis(emission, idx, axis=-1)
    actual = np.take_along_axis(raw, x[:, None, None, :, None], axis=-1)[..., 0]
    weights = _filter(actual, transition, independent)
    mass = (weights[..., None]*raw).sum(axis=2)
    cdf = np.zeros((*mass.shape[:-1], k+1), np.int64)
    mass.cumsum(axis=-1, out=cdf[..., 1:])
    # A prefix with r undisclosed bits is a contiguous interval of width 2**r.
    # Mask the current bit and every future bit before accessing the CDF.
    r = np.arange(w, 0, -1)
    left = (x[:, None, :, None] >> r) << r
    def at(boundary):
        return np.take_along_axis(cdf, boundary, axis=-1)
    end = at(left + (1 << r))
    total = end - at(left)
    ones = end - at(left + (1 << (r-1)))
    # At most 1024 * 64**4 units before scaling by 65536, safely within int64.
    wire = ((ones << 16) + total//2)//total
    q = wire.transpose(0, 2, 3, 1).reshape(-1, wire.shape[1])[:len(y)]
    return np.clip(q, 128, 65408).astype(np.int32)


def members(y, laws, mode="pulse"):
    """Issue [tick, policy, width] paths from already transformed laws."""
    y = _bits(y)
    laws = _table(laws, 5)
    check(mode == "pulse" or mode in CONTROLS, "Unknown Pulse mode")
    return np.stack([_width(y, w, laws[:, i], mode == "independent")
                     for i, w in enumerate(WIDTHS)], axis=2)


def controls(y):
    """Issue [tick, private control, width] paths."""
    y = _bits(y)
    return np.stack([_width(y, w) for w in WIDTHS], axis=2)
