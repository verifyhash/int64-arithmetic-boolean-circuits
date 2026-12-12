#!/usr/bin/env python3
"""
Standalone, zero-dependency verifier for the 64-bit integer arithmetic zero-NOT
Boolean circuit suite (14 circuits over {AND, XOR, XNOR}: adder64, sub64, neg64,
mult64, mult2_64, udivide64, divide64).
"""
import json
import os
import random
import re

HERE = os.path.dirname(os.path.abspath(__file__))
M64 = (1 << 64) - 1


def parse_slp(path, n_in, n_out):
    inputs = None
    outputs = None
    gates = []
    defined = set()
    with open(path, "r", encoding="utf-8") as f:
        for lineno, raw in enumerate(f, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("Inputs:"):
                assert inputs is None, f"{path}:{lineno}: duplicate Inputs"
                inputs = line.split()[1:]
                defined.update(inputs)
                continue
            if line.startswith("Outputs:"):
                assert outputs is None, f"{path}:{lineno}: duplicate Outputs"
                outputs = line.split()[1:]
                continue
            parts = line.split()
            assert len(parts) == 4, f"{path}:{lineno}: bad gate line: {line}"
            op, out, a, b = parts
            assert op in ("AND", "XOR", "XNOR"), f"{path}:{lineno}: forbidden op {op}"
            assert a in defined and b in defined, f"{path}:{lineno}: undefined operand ({a}, {b})"
            assert out not in defined, f"{path}:{lineno}: duplicate assignment to {out}"
            defined.add(out)
            gates.append((op, out, a, b))
    assert inputs == [f"x{i}" for i in range(n_in)], f"{path}: unexpected Inputs header"
    assert outputs == [f"y{i}" for i in range(n_out)], f"{path}: unexpected Outputs header"
    for y in outputs:
        assert y in defined, f"{path}: output {y} never assigned"
    return inputs, outputs, gates


def compute_stats(inputs, outputs, gates):
    depth = {w: 0 for w in inputs}
    adepth = {w: 0 for w in inputs}
    counts = {"AND": 0, "XOR": 0, "XNOR": 0}
    for op, out, a, b in gates:
        counts[op] += 1
        depth[out] = max(depth[a], depth[b]) + 1
        adepth[out] = max(adepth[a], adepth[b]) + (1 if op == "AND" else 0)
    live = set(outputs)
    for _, out, a, b in reversed(gates):
        if out in live:
            live.add(a)
            live.add(b)
    dead = sum(1 for _, out, _, _ in gates if out not in live)
    return {
        "total_gates": len(gates),
        "and": counts["AND"],
        "xor": counts["XOR"],
        "xnor": counts["XNOR"],
        "not": 0,
        "gate_depth": max(depth[y] for y in outputs),
        "and_depth": max(adepth[y] for y in outputs),
        "dead_gates": dead,
    }


def eval_bitsliced(inputs, outputs, gates, vecs):
    n = len(vecs)
    mask = (1 << n) - 1
    vals = {}
    for i, w in enumerate(inputs):
        v = 0
        for k, vec in enumerate(vecs):
            if (vec >> i) & 1:
                v |= 1 << k
        vals[w] = v
    for op, out, a, b in gates:
        va, vb = vals[a], vals[b]
        if op == "AND":
            vals[out] = va & vb
        elif op == "XOR":
            vals[out] = va ^ vb
        elif op == "XNOR":
            vals[out] = (va ^ vb) ^ mask
    return [vals[y] for y in outputs]


def pack_ints(int_list, n_bits):
    out = []
    for i in range(n_bits):
        v = 0
        for k, x in enumerate(int_list):
            if (x >> i) & 1:
                v |= 1 << k
        out.append(v)
    return out


def ref_sdiv(a_u, b_u):
    sa = a_u - (1 << 64) if (a_u >> 63) else a_u
    sb = b_u - (1 << 64) if (b_u >> 63) else b_u
    if sb == 0:
        return 1 if sa < 0 else M64
    q = abs(sa) // abs(sb)
    if (sa < 0) ^ (sb < 0):
        q = -q
    return q & M64


def build_vectors(prim):
    rng = random.Random(20261212)
    edges = [0, 1, 2, 7, (1 << 32) - 1, 1 << 32, (1 << 63) - 1, 1 << 63, M64 - 1, M64]
    if prim == "neg64":
        vecs = edges + [rng.getrandbits(64) for _ in range(4096)]
        return vecs, [(-x) & M64 for x in vecs]
    if prim in ("adder64", "sub64", "mult64", "mult2_64"):
        vecs = [a | (b << 64) for a in edges for b in edges] + [
            rng.getrandbits(64) | (rng.getrandbits(64) << 64) for _ in range(2048)
        ]
        if prim == "adder64":
            exps = [((v & M64) + ((v >> 64) & M64)) & M64 for v in vecs]
        elif prim == "sub64":
            exps = [((v & M64) - ((v >> 64) & M64)) & M64 for v in vecs]
        elif prim == "mult64":
            exps = [((v & M64) * ((v >> 64) & M64)) & M64 for v in vecs]
        else:
            exps = [(v & M64) * ((v >> 64) & M64) for v in vecs]
        return vecs, exps
    if prim == "udivide64":
        vecs = [a | (b << 64) for a in edges for b in edges if b != 0] + [a | (0 << 64) for a in (0, 1, 100, M64)]
        for _ in range(2048):
            a = rng.getrandbits(64)
            bits_b = rng.choice([1, 4, 8, 16, 32, 48, 63, 64])
            b = rng.randrange(1, 1 << bits_b)
            vecs.append(a | (b << 64))
        exps = [M64 if ((v >> 64) & M64) == 0 else ((v & M64) // ((v >> 64) & M64)) for v in vecs]
        return vecs, exps
    if prim == "divide64":
        vecs = [a | (b << 64) for a in edges for b in edges]
        for _ in range(2048):
            sa = rng.getrandbits(64)
            bits_b = rng.choice([1, 4, 8, 16, 32, 48, 63])
            sb = rng.randrange(1, 1 << bits_b)
            if rng.getrandbits(1):
                sb = (-sb) & M64
            if not (sa == (1 << 63) and sb == M64):
                vecs.append(sa | (sb << 64))
        exps = [ref_sdiv(v & M64, (v >> 64) & M64) for v in vecs]
        return vecs, exps
    raise ValueError(prim)


def main():
    idx_path = os.path.join(HERE, "circuits", "index.json")
    with open(idx_path, "r", encoding="utf-8") as f:
        entries = json.load(f)

    fn_re = re.compile(r"_a(\d+)_ad(\d+)_g(\d+)_gd(\d+)\.slp$")
    cache = {}
    for rec in entries:
        rel = rec["file"]
        path = os.path.join(HERE, rel)
        n_in, n_out, prim = rec["inputs"], rec["outputs"], rec["primitive"]

        inputs, outputs, gates = parse_slp(path, n_in, n_out)
        st = compute_stats(inputs, outputs, gates)
        for key in ("total_gates", "and", "xor", "xnor", "not", "gate_depth", "and_depth", "dead_gates"):
            assert st[key] == rec[key], f"{rel}: {key} mismatch ({st[key]} vs index {rec[key]})"
        assert st["not"] == 0 and st["dead_gates"] == 0

        m = fn_re.search(rel)
        assert m, f"{rel}: filename missing stats"
        assert tuple(map(int, m.groups())) == (st["and"], st["and_depth"], st["total_gates"], st["gate_depth"])

        if prim not in cache:
            cache[prim] = build_vectors(prim)
        vecs, exps = cache[prim]

        for start in range(0, len(vecs), 1024):
            sub_v = vecs[start : start + 1024]
            sub_e = exps[start : start + 1024]
            got = eval_bitsliced(inputs, outputs, gates, sub_v)
            assert got == pack_ints(sub_e, n_out), f"{rel}: mismatch in chunk {start}"

        op, out, a, b = gates[-1]
        mut_op = "XNOR" if op == "XOR" else ("XOR" if op == "XNOR" else "XOR")
        mut_gates = gates[:-1] + [(mut_op, out, a, b)]
        mut_got = eval_bitsliced(inputs, outputs, mut_gates, vecs[:16])
        assert mut_got != pack_ints(exps[:16], n_out), f"{rel}: mutation control failed"

        print(
            f"[PASS] {rec['name']:20s} | {n_in:3d}->{n_out:3d}b | "
            f"A={st['and']:5d} AD={st['and_depth']:4d} G={st['total_gates']:5d} GD={st['gate_depth']:4d} | {len(vecs)} vecs + mutation"
        )

    print(f"\nALL {len(entries)} 64-BIT INTEGER ARITHMETIC CIRCUITS VERIFIED 100%.")


if __name__ == "__main__":
    main()
