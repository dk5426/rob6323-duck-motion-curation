"""Selection rules. ids: motion ids; score: id -> tracking score (lower is better); typ: id -> motion type."""
import random


def type_rank(ids, score, typ):
    """Rank of each motion's score among the motions of its type, scaled to (0, 1)."""
    out = {}
    for t in set(typ[i] for i in ids):
        T = sorted((i for i in ids if typ[i] == t), key=lambda i: score[i])
        out.update({i: (k + 0.5) / len(T) for k, i in enumerate(T)})
    return out


def fixed_count(ids, score, typ, k=84):
    """Type-normalised, fixed count: the k motions with the lowest within-type rank."""
    r = type_rank(ids, score, typ)
    return sorted(ids, key=lambda i: r[i])[:k]


def threshold(ids, score, typ, ratio=1.5):
    """Type-normalised threshold: split each type's scores where the between-group variance is largest (Otsu) and drop
    the upper group only if its mean is at least `ratio` times the lower group's."""
    keep = []
    for t in sorted(set(typ[i] for i in ids)):
        T = sorted((i for i in ids if typ[i] == t), key=lambda i: score[i])
        v = [score[i] for i in T]
        best, cut = -1.0, len(T)
        for k in range(1, len(T)):
            lo, hi = sum(v[:k]) / k, sum(v[k:]) / (len(T) - k)
            b = k * (len(T) - k) * (lo - hi) ** 2
            if b > best:
                best, cut = b, k
        split = cut < len(T) and sum(v[cut:]) / (len(T) - cut) >= ratio * sum(v[:cut]) / cut
        keep += T[:cut] if split else T
    return keep


def raw_error(ids, score, k=84):
    """The k motions with the lowest score over the whole library."""
    return sorted(ids, key=lambda i: score[i])[:k]


def random_pick(ids, seed, k=84):
    return random.Random(seed).sample(ids, k)
