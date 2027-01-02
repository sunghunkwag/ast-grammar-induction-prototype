"""Independent set prediction and training, without the production implementation.

Build word lattices one width at a time. Each row has a private sliding window
of signed cases. Split the windows into negative and positive histograms and
differentiate their sparse projections through the ideal likelihood.
"""
from itertools import product
from numbers import Integral

import numpy as np
from scipy.sparse import csr_matrix
from scipy.special import expit, logsumexp, softmax


_MODES = ("standard", "shuffle", "ungated", "blind", "frozen", "short", "no_counts")
_TABLE = np.array([(1, *p) for p in product((-1, 0, 1), repeat=4)], dtype=float)
_TABLE.flags.writeable = False


def initial():
    rng = np.random.default_rng(13271)
    signs = rng.integers(0, 2, size=120) * 2 - 1
    return signs / np.repeat([4., 8., 16.], [40, 64, 16])


def quantize(parameters):
    x = np.asarray(parameters)
    if (x.shape[-1:] != (120,) or not x.size or x.dtype.kind not in "iuf"
            or not np.isfinite(x).all() or (x < -2).any() or (x > 2).any()):
        raise ValueError("Expected finite bounded model parameters")
    return np.floor(x * 4096. + .5).astype(np.int16)


def _signed(y):
    a = np.asarray(y)
    if (a.ndim != 1 or not 1 <= len(a) <= 1600 or a.dtype.kind not in "biuf"
            or not np.all((a == 0) | (a == 1))):
        raise ValueError("Expected a binary fragment of up to 1600 observations")
    return a.astype(np.int8) * 2 - 1


def _records(signed, width, size, shuffle=False):
    """Use zeros only for absent entries. A missing older label masks an entire pair."""
    t = len(signed)
    labels = np.pad(signed, (0, (-t) % width)).reshape(-1, width)
    contexts = np.zeros((*labels.shape, 4), dtype=np.int8)
    for lag in (1, 2):
        contexts[lag:, :, lag - 1] = labels[:-lag]
        contexts[:, lag:, lag + 1] = labels[:, :-lag]

    def windows(data):
        padded = np.pad(data, [(size, 0)] + [(0, 0)] * (data.ndim - 1))
        view = np.lib.stride_tricks.sliding_window_view(padded, size + 1, axis=0)
        return view.reshape((-1, *view.shape[2:]))[:t]

    # The final column holds the query. Keep its context and never its label.
    relation = windows(contexts)
    past = windows(labels)[:, :-1]
    if shuffle:
        live = np.count_nonzero(past, axis=1)
        rows = np.flatnonzero(live)
        shifted = np.zeros_like(past)
        shifted[:, 1:] = past[:, :-1]
        shifted[rows, size-live[rows]] = past[rows, -1]
        past = shifted
    return relation[:, :, -1:], relation[:, :, :-1], past


def _wire(p):
    if not np.isfinite(p).all():
        raise ArithmeticError("Nonfinite forecast")
    return np.clip(np.floor(p*65536 + .5), 512, 65024).astype(np.int32)


def baselines(y):
    """Return Kernel, Exact and Counts in that order."""
    signed = _signed(y)
    out = np.empty((len(signed), 3, 16), dtype=float)
    for w in range(2, 18):
        now, old, labels = _records(signed, w, 32)
        distance = np.count_nonzero(now != old, axis=1)
        for i, weights in enumerate((np.exp2(-2. * distance), distance == 0, np.ones_like(distance))):
            ones = np.sum(weights * (labels > 0), axis=1)
            zeros = np.sum(weights * (labels < 0), axis=1)
            out[:, i, w-2] = (.5 + ones) / (1. + ones + zeros)
    return _wire(out)


class _Cases:
    """Two sparse rows per prediction, one per observed sign."""
    def __init__(self, y, mode="standard"):
        self.signed = _signed(y)
        ticks = len(self.signed)
        counts = np.empty((ticks, 16, 2, 81), dtype=np.uint8)
        for w in range(2, 18):
            now, old, labels = _records(self.signed, w, 4 if mode == "short" else 32,
                                        mode == "shuffle")
            if mode == "blind":
                address = np.full_like(labels, 40)
            else:
                # Lexicographic order on the four ternary coordinates.
                address = 40 + np.einsum("tij,i->tj", old*now, [27, 9, 3, 1])
            row, col = np.nonzero(labels)
            loc = (2 * row + (labels[row, col] > 0)) * 81 + address[row, col]
            counts[:, w-2] = np.bincount(loc, minlength=162*ticks).reshape(ticks, 2, 81)
        n0, n1 = counts.sum(axis=3, dtype=float).reshape(-1, 2).T
        self.prior = np.log(n1 + .5) - np.log(n0 + .5)
        if mode == "no_counts":
            self.prior.fill(0.)
        self.scale = 1. / np.sqrt(np.maximum(1., n0+n1))
        self.hist = csr_matrix(counts.reshape(-1, 81), dtype=float)

    def portion(self, start, stop):
        rows = slice(start*16, stop*16)
        return (self.signed[start:stop], self.hist[start*32:stop*32],
                self.prior[rows], self.scale[rows])


def _encode(embedding, hist, scale):
    neg, pos = (hist @ embedding).reshape(len(scale), 2, -1).transpose(1, 0, 2)
    unsigned = (pos + neg) * scale[:, None]
    signed = (pos - neg) * scale[:, None]
    return unsigned, np.tanh(signed)


def _batch(portion, parameters):
    """Project up to eight distinct encoders in one sparse multiplication."""
    y, hist, prior, scale = portion
    k = len(parameters)
    encoders = parameters[:, :40].reshape(k, 5, 8)
    gate = parameters[:, 40:104].reshape(k, 8, 8)
    v, g = parameters[:, 104:112], parameters[:, 112:]
    embedding = np.tanh(_TABLE @ encoders.transpose(1, 0, 2).reshape(5, -1))
    unsigned, evidence = _encode(embedding, hist, scale)
    by_model = unsigned.reshape(-1, k, 8).transpose(1, 0, 2)
    condition = np.tanh(by_model @ gate)
    weights = v[:, None, :] + g[:, None, :] * condition
    logits = prior[:, None] + np.einsum("knh,nkh->nk", weights, evidence.reshape(-1, k, 8))
    return _wire(expit(logits)).reshape(len(y), 16, k).transpose(0, 2, 1)


def members(y, laws, mode="standard"):
    units = np.asarray(laws)
    if (units.ndim != 2 or units.shape[1] != 120 or not 1 <= len(units) <= 256
            or units.dtype != np.int16 or units.min() < -8192 or units.max() > 8192):
        raise ValueError("Expected a bank of signed 16-bit policies in the registered box")
    if not isinstance(mode, str) or mode not in _MODES:
        raise ValueError("Unknown intervention")
    parameters = units / 4096.
    if mode == "frozen":
        parameters[:, :40] = initial()[:40]
    elif mode == "ungated":
        parameters[:, 112:] = 0.
    cases = _Cases(y, mode)
    portion = cases.portion(0, len(cases.signed))
    return np.concatenate([_batch(portion, parameters[i:i+8]) for i in range(0, len(units), 8)],
                          axis=1)


def _differentiate(portion, parameters, additive=False):
    y, hist, prior, scale = portion
    E, W = parameters[:40].reshape(5, 8), parameters[40:104].reshape(8, 8)
    v, g = parameters[104:112], parameters[112:]
    if additive:
        g = np.zeros(8)
    embedding = np.tanh(_TABLE @ E)
    unsigned, evidence = _encode(embedding, hist, scale)
    gate = np.tanh(unsigned @ W)
    weights = v + g*gate
    logits = prior + (evidence*weights).sum(axis=1)
    margin = logits.reshape(-1, 16) * y[:, None]
    log_like = -np.logaddexp(0., -margin).sum(axis=0)
    loss = (np.log(16.) - logsumexp(log_like)) / len(y)
    d = ((-y[:, None] * expit(-margin)) * softmax(log_like)).reshape(-1, 1) / len(y)
    dv = (d * evidence).sum(axis=0)
    dg = np.zeros(8) if additive else (d * evidence * gate).sum(axis=0)
    dgate = (d * evidence * g) * (1. - gate**2)
    dW = unsigned.T @ dgate
    da = dgate @ W.T
    db = d * weights * (1. - evidence**2)
    # Undo the independent positive and negative contributions to the two pools.
    ds = np.stack((da-db, da+db), axis=1) * scale[:, None, None]
    de = hist.T @ ds.reshape(-1, 8)
    dE = _TABLE.T @ (de * (1. - embedding**2))
    grad = np.concatenate((dE.ravel(), dW.ravel(), dv, dg))
    if not np.isfinite(loss) or not np.isfinite(grad).all():
        raise ArithmeticError("Invalid training objective or gradient")
    return loss, grad


class _Optimizer:
    def __init__(self, additive=False):
        self.x = initial()
        self.additive = additive
        if additive:
            self.x[112:] = 0.
        self.n = 0
        self.m = np.zeros(120)
        self.v = np.zeros(120)

    def step(self, portion):
        loss, g = _differentiate(portion, self.x, self.additive)
        self.n += 1
        self.m = .9*self.m + .1*g
        self.v = .999*self.v + .001*g*g
        m = self.m / (1.-.9**self.n)
        v = self.v / (1.-.999**self.n)
        self.x = np.clip(self.x - .04*m/(np.sqrt(v) + 1e-8), -2., 2.)
        return loss


def fit(y, additive=False, steps=12):
    if not isinstance(steps, Integral) or not 0 <= steps <= 12:
        raise ValueError("Unexpected optimization budget")
    cases = _Cases(y)
    portion = cases.portion(0, len(cases.signed))
    opt = _Optimizer(additive)
    losses = [opt.step(portion) for _ in range(steps)]
    losses.append(_differentiate(portion, opt.x, additive)[0])
    return quantize(opt.x), np.asarray(losses)


def scratch(y):
    cases = _Cases(y)
    size = len(cases.signed)
    wire = np.empty((size, 2, 16), dtype=np.int32)
    schedule = np.empty((2, (size-1)//256, 120), dtype=np.int16)
    live = _Optimizer()
    for index, t in enumerate(range(0, size, 256)):
        replay = _Optimizer()
        if t:
            prefix = cases.portion(0, t)
            live.step(prefix)
            for _ in range(12):
                replay.step(prefix)
        pair = quantize(np.stack((replay.x, live.x)))
        if t:
            schedule[:, index-1] = pair
        block = cases.portion(t, min(size, t+256))
        wire[t:t+256] = _batch(block, pair / 4096.)
    return wire, schedule
