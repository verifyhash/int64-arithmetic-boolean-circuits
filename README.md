# 64-Bit Integer Arithmetic Zero-NOT Boolean Circuits (14-Circuit Pareto Frontier vs Bristol Fashion)

Fourteen verified, zero-NOT, zero-dead-gate straight-line Boolean circuits over `{AND, XOR, XNOR}` implementing the 64-bit integer arithmetic primitives of the **Bristol Fashion MPC-Circuits** suite (`adder64`, `sub64`, `neg64`, `mult64`, `mult2_64`, `udivide64`, `divide64`; [nigelsmart.github.io/MPC-Circuits](https://nigelsmart.github.io/MPC-Circuits/)).

This release provides concrete, machine-verified **Pareto trade-off netlists** (`min_and`, `balanced`, and `min_ad` profiles) improving on the specific 64-bit Bristol Fashion `.txt` netlists:
- **Strict simultaneous dominance on AND count, total gates, and `0` NOTs (at equal or lower depth):**
  - `mult2_64_min_and`: **`5,584` AND** (`-31.3%` vs Bristol Fashion `8,128`), **`17,973` total gates** (`-35.9%` vs `28,032`), `AD = 127` (equal to `127`), `GD = 385` (`-23.0%` vs `500`), `0 NOT`.
  - `mult64_min_and`: **`3,798` AND** (`-5.8%` vs Bristol Fashion `4,033`), **`11,477` total gates** (`-16.1%` vs `13,675`), `AD = 63` (equal to `63`), `GD = 196` (`-36.6%` vs `309`), `0 NOT`.
  - `divide64_min_and`: **`4,410` AND** (`-5.4%` vs Bristol Fashion `4,664`), **`19,220` total gates** (`-35.8%` vs `29,926`), **`AD = 2,330`** (`1.78x` shallower than `4,158`), `GD = 6,681` (`1.88x` shallower than `12,542`), `0 NOT` (vs `445 INV`).
- **Low-`AD` Pareto trade-off profiles** (trading extra AND/XOR gates for dramatically lower multiplicative depth, instantiating textbook Sklansky/Brent-Kung prefix adders and Wallace carry-save trees):
  - `mult2_64_min_ad`: **`AD = 17`** (`7.47x` shallower than `127`, `GD = 43` vs `500`, at `9,197` AND).
  - `mult64_min_ad`: **`AD = 15`** (`4.20x` shallower than `63`, matching the ShallowCC `2*log2(64)+3 = 15` formula depth; `GD = 38` vs `309`, at `4,387` AND).
  - `divide64_min_ad`: **`AD = 467`** (`8.90x` shallower than `4,158`, `GD = 920` vs `12,542`, at `13,153` AND); `udivide64_min_ad`: **`AD = 453`** (`4.87x` shallower than `2,204`, `GD = 903` vs `6,426`, at `12,592` AND).
  - `adder64` / `sub64` / `neg64` `min_ad` & `brent_kung`: standard textbook parallel-prefix depth/size trade-offs (`AD = 7/7/6` vs `63/63/62`, using additional AND/XOR gates as shown in the table below).
- **AND-count trade-off profile (`udivide64_min_and`):** **`4,221` AND** (`-1.5%` vs `4,285`, equal `AD = 2,204`, `GD = 6,362` vs `6,426`, trading `+8.9%` total gates `18,462` vs `16,952`).

> **Division edge-case semantics:** Matching standard restoring-division conventions, `udivide64(a, 0)` returns all-ones (`0xFFFFFFFFFFFFFFFF`); signed `divide64(a, 0)` applies the quotient-sign negation to the all-ones unsigned quotient, returning `-1` (`0xFFFFFFFFFFFFFFFF`) for non-negative dividends `a >= 0` and `+1` (`0x0000000000000001`) for negative dividends `a < 0`; and signed `divide64(INT64_MIN, -1)` wraps to `INT64_MIN` (`0x8000000000000000`).

## Complete Comparison Table

All metrics below are computed directly from `circuits/index.json` and the measured upstream Bristol Fashion `.txt` files. **Signed convention:** every percentage is `(ours - BF) / BF`, so **negative (`-`) always means smaller/shallower (better)** and **positive (`+`) always means larger/deeper (trade-off)**:

| Circuit | I/O Bits | `#AND` (vs BF) | `AD` (vs BF) | Total Gates (vs BF) | `#NOT` (vs BF `INV`) | `GD` (vs BF) |
| --- | :---: | ---: | ---: | ---: | ---: | ---: |
| `adder64_brent_kung` | `128 -> 64` | **`229`** (`+263.5%` vs `63`) | **`11`** (`-82.5%` vs `63`) | `470` (`+25.0%` vs `376`) | `0` (vs `0`) | `22` (`-88.3%` vs `188`) |
| `adder64_min_ad` | `128 -> 64` | **`373`** (`+492.1%` vs `63`) | **`7`** (`-88.9%` vs `63`) | `686` (`+82.4%` vs `376`) | `0` (vs `0`) | `14` (`-92.6%` vs `188`) |
| `sub64_min_and` | `128 -> 64` | **`63`** (`0.0%` vs `63`) | **`63`** (`0.0%` vs `63`) | `377` (`-14.1%` vs `439`) | `0` (vs `63`) | `190` (`+0.5%` vs `189`) |
| `sub64_min_ad` | `128 -> 64` | **`373`** (`+492.1%` vs `63`) | **`7`** (`-88.9%` vs `63`) | `814` (`+85.4%` vs `439`) | `0` (vs `63`) | `16` (`-91.5%` vs `189`) |
| `neg64_min_ad` | `64 -> 64` | **`186`** (`+200.0%` vs `62`) | **`6`** (`-90.3%` vs `62`) | `345` (`+81.6%` vs `190`) | `0` (vs `64`) | `9` (`-86.2%` vs `65`) |
| `mult64_min_and` | `128 -> 64` | **`3,798`** (`-5.8%` vs `4,033`) | **`63`** (`0.0%` vs `63`) | `11,477` (`-16.1%` vs `13,675`) | `0` (vs `0`) | `196` (`-36.6%` vs `309`) |
| `mult64_balanced` | `128 -> 64` | **`4,243`** (`+5.2%` vs `4,033`) | **`18`** (`-71.4%` vs `63`) | `12,048` (`-11.9%` vs `13,675`) | `0` (vs `0`) | `43` (`-86.1%` vs `309`) |
| `mult64_min_ad` | `128 -> 64` | **`4,387`** (`+8.8%` vs `4,033`) | **`15`** (`-76.2%` vs `63`) | `12,264` (`-10.3%` vs `13,675`) | `0` (vs `0`) | `38` (`-87.7%` vs `309`) |
| `mult2_64_min_and` | `128 -> 128` | **`5,584`** (`-31.3%` vs `8,128`) | **`127`** (`0.0%` vs `127`) | `17,973` (`-35.9%` vs `28,032`) | `0` (vs `0`) | `385` (`-23.0%` vs `500`) |
| `mult2_64_min_ad` | `128 -> 128` | **`9,197`** (`+13.2%` vs `8,128`) | **`17`** (`-86.6%` vs `127`) | `25,639` (`-8.5%` vs `28,032`) | `0` (vs `0`) | `43` (`-91.4%` vs `500`) |
| `udivide64_min_and` | `128 -> 64` | **`4,221`** (`-1.5%` vs `4,285`) | **`2,204`** (`0.0%` vs `2,204`) | `18,462` (`+8.9%` vs `16,952`) | `0` (vs `64`) | `6,362` (`-1.0%` vs `6,426`) |
| `udivide64_min_ad` | `128 -> 64` | **`12,592`** (`+193.9%` vs `4,285`) | **`453`** (`-79.4%` vs `2,204`) | `30,077` (`+77.4%` vs `16,952`) | `0` (vs `64`) | `903` (`-85.9%` vs `6,426`) |
| `divide64_min_and` | `128 -> 64` | **`4,410`** (`-5.4%` vs `4,664`) | **`2,330`** (`-44.0%` vs `4,158`) | `19,220` (`-35.8%` vs `29,926`) | `0` (vs `445`) | `6,681` (`-46.7%` vs `12,542`) |
| `divide64_min_ad` | `128 -> 64` | **`13,153`** (`+182.0%` vs `4,664`) | **`467`** (`-88.8%` vs `4,158`) | `28,847` (`-3.6%` vs `29,926`) | `0` (vs `445`) | `920` (`-92.7%` vs `12,542`) |

## Constructions and Attribution

> **Scope and attribution note:** The underlying binary arithmetic and MPC circuit-synthesis techniques used here are established prior art: Karatsuba multiplication for garbled circuits (Karatsuba & Ofman 1962; Henecka et al., *TASTY*, ACM CCS 2010), optimized garbled-circuit adders/subtracters (Kolesnikov, Sadeghi & Schneider, CANS 2009, ePrint 2009/411), depth-optimized parallel-prefix adders and multipliers for MPC/GMW (Sklansky 1960; Brent & Kung 1982; Wallace 1964; Schneider & Zohner, FC 2013; Demmler et al., ACM CCS 2015; Büscher et al., *ShallowCC*, ESORICS 2016), and restoring binary division. The contribution of this release is the standalone, machine-verified set of 14 zero-NOT `{AND, XOR, XNOR}` netlists providing concrete Pareto points improving on the specific 64-bit Bristol Fashion `.txt` benchmark files.

## Verification

```bash
python3 verify_int64.py
sha256sum -c SHA256SUMS
```

## References

- N. P. Smart et al., *Bristol Fashion MPC Circuits* (`adder64.txt`, `sub64.txt`, `neg64.txt`, `mult64.txt`, `mult2_64.txt`, `udivide64.txt`, `divide64.txt`), [https://nigelsmart.github.io/MPC-Circuits/](https://nigelsmart.github.io/MPC-Circuits/).
- V. Kolesnikov, A.-R. Sadeghi, and T. Schneider, *Improved Garbled Circuit Building Blocks and Applications to Auctions and Computing Minima*, CANS 2009 (IACR ePrint 2009/411).
- W. Henecka, S. Kögl, A.-R. Sadeghi, T. Schneider, and I. Wehrenberg, *TASTY: Tool for Automating Secure Two-Party Computations*, ACM CCS 2010.
- T. Schneider and M. Zohner, *GMW vs. Yao? Efficient Secure Two-Party Computation with Low Depth Circuits*, FC 2013.
- D. Demmler, G. Dessouky, F. Koushanfar, A.-R. Sadeghi, T. Schneider, and S. Zeitouni, *Automated Synthesis of Optimized Circuits for Secure Computation*, ACM CCS 2015.
- N. Büscher, A. Holzer, A. Weber, and S. Katzenbeisser, *Compiling Low Depth Circuits for Practical Secure Computation* (*ShallowCC*), ESORICS 2016.
- E. Testa, M. Soeken, L. Amarù, and G. De Micheli, *Reducing the Multiplicative Complexity in Logic Networks for Cryptography and Security Applications*, ACM/IEEE DAC 2019; *A Logic Synthesis Toolbox for Reducing the Multiplicative Complexity in Logic Networks*, DATE 2020 (IACR ePrint 2020/706).
- A. Patra, P. Schmidt, T. Schneider, A. Suresh, and H. Yalame, *SynCirc: Automatic Synthesis of Depth-Optimized Circuits for Secure Computation*, IEEE Trans. Computers 2026 (IACR ePrint 2026/561).
- Z. Zhao and M. Ikeda, *Optimization of AND-Gate-Sparse Circuit Synthesis for Multi-party Computation Systems with Local Communications*, DATE 2026.
- A. Karatsuba, Y. Ofman (1962); C. S. Wallace (1964); J. Sklansky (1960); R. P. Brent, H. T. Kung (1982).

## License

MIT License — see [LICENSE](LICENSE).
