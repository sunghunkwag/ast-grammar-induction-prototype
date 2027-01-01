"""External replay of bounded private change profiles and dormant read controls."""
import numpy as np

WIDTHS = range(2, 34)


class _Profile:
    __slots__ = ("n", "changes", "last", "fit", "rates")

    def __init__(self, width):
        self.n = 0
        self.changes = [0] * width
        self.last = 0
        self.fit = False
        self.rates = [0.5] * width

    def cell(self, group):
        return 4 * self.fit + 2 * (group - self.last >= 4) + (self.n >= 4)

    def assign(self, group, changes):
        self.last = group
        self.n += 1
        self.changes = [e + d for e, d in zip(self.changes, changes, strict=True)]
        self.rates = [(2 * e + 1) / (2 * self.n + 2) for e in self.changes]


def _wire(last, probability):
    raw = 1.0 - probability if last else probability
    return min(65535, max(1, int(65536 * raw + 0.5)))


def _one(y, s, codes, cells, extra, stats):
    # Slots are active, most recently displaced and older. A hypothetical
    # fresh profile remains outside the archive until it wins a full group.
    profiles = [_Profile(s)]
    restart, independent = _Profile(s), _Profile(s)
    fair = 0.5 ** s
    for g, start in enumerate(range(s, len(y), s), 1):
        stop = min(start + s, len(y))
        active = profiles[0].rates
        recent = profiles[1].rates if len(profiles) > 1 else None
        older = profiles[2].rates if len(profiles) > 2 else None
        for k, profile in enumerate(profiles[1:]):
            cells[start:stop, k] = profile.cell(g)
        a = u = 4.0
        b = 2.0 if recent else 0.0
        c = 2.0 if older else 0.0
        f = 1.0
        changes = []
        for j, t in enumerate(range(start, stop)):
            last = y[t - s]
            p = active[j]
            q = recent[j] if recent else 0.5
            r = older[j] if older else 0.5
            v = independent.rates[j]
            # Unnormalized likelihoods of permitted explanations are the
            # same for all four read policies. Only the denominator and
            # corresponding weighted sum vary. Fresh is present in each.
            ap, bq, cr, half = a * p, b * q, c * r, f * 0.5
            codes[t] = (_wire(last, (ap + half) / (a + f)),
                        _wire(last, (ap + bq + half) / (a + b + f)),
                        _wire(last, (ap + cr + half) / (a + c + f)),
                        _wire(last, (ap + bq + cr + half) / (a + b + c + f)))
            extra[t] = (_wire(last, restart.rates[j]), _wire(last, (u * v + half) / (u + f)))

            change = last ^ y[t]
            changes.append(change)
            if change:
                a, b, c, u = ap, bq, cr, u * v
            else:
                a *= 1.0 - p
                b *= 1.0 - q
                c *= 1.0 - r
                u *= 1.0 - v
            f = half

        if stop - start != s:
            break
        weights = a, b, c, f
        win = weights.index(max(weights))
        stats[0] += 1
        stats[1 + win] += 1
        stats[6] += len(profiles) > 1
        stats[7] += len(profiles) > 2
        for k, profile in enumerate(profiles):
            profile.fit = weights[k] > (4 if k == 0 else 2) * fair
        if win:
            restart = _Profile(s)
            if win == 3:
                if len(profiles) == 3:
                    profiles.pop()
                    stats[5] += 1
                profiles.insert(0, _Profile(s))
            else:
                profiles.insert(0, profiles.pop(win))
        profiles[0].assign(g, changes)
        restart.assign(g, changes)
        if f > u:
            independent = _Profile(s)
        independent.assign(g, changes)


def bank(y):
    """Columns of codes are neither, recent, older and both. Cell 8 means absent.

    Extra columns are reset on every unrestricted switch, then a separate
    active/fresh process. Statistics count only complete post-initial groups.
    """
    y = np.asarray(y)
    if (y.ndim != 1 or not 1 <= len(y) <= 1600 or y.dtype.kind not in 'biuf'
            or not np.all((y == 0) | (y == 1))):
        raise ValueError("Expected a fragment of 1 to 1600 raw bits")
    y = y.astype(np.int32).tolist()
    codes = np.full((len(y), 32, 4), 32768, np.int32)
    cells = np.full((len(y), 32, 2), 8, np.int8)
    extra = np.full((len(y), 32, 2), 32768, np.int32)
    stats = np.zeros((32, 8), np.int64)
    for i, s in enumerate(WIDTHS):
        _one(y, s, codes[:, i], cells[:, i], extra[:, i], stats[i])
    return dict(codes=codes, cells=cells, extra=extra, stats=stats)
