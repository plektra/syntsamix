# Simulation

ngspice models and results. Each folder has a `run.py` (or netlists), a `results.txt` and a `README.md`.

- `filter/`: SSI2144 behavioural model and gain structure (decisions 12, 50); also the breadboard plan (`BREADBOARD.md`), its schematic, layout and order files; `hpf.py` and `svf.lib`: the 12 dB/oct high-pass study (**[proposed]**, README section "High-pass study").
- `compressor/`: detector and gain computer (decision 89).
- `sidechain/`: sidechain LPF and ducker (decision 90).
- `level/`: channel fader law and ducking in the control summer (decisions 72, 97, 102).
- `cutoff/`: channel cutoff summer with the zener clamp (decision 165).
- `BENCH.md`: test equipment, leads and clips, how to drive and measure, the bench test plan, soldering and cleaning.

Working knowledge:
- `compressor/run.py` and `sidechain/run.py` share a TL072-like op-amp model (GBW from 53 pF, about ±0.69 mA output current limit).
- `level/run.py` adds an OPA2171-like rail-to-rail model (`rro`). The shared `run()` parser reads only `name = value` lines: in a `.control` block, `let x=v(node)` then `print x`.
- AC `.measure` needs `.save v(node)`; `vm()`/`vdb()` give a harmless parse warning. Avoid the node name `in` and the parameter name `sgn` (an ngspice function).
- Record outcomes in the decision files (`docs/decisions/`) and keep `results.txt` in sync with the scripts.
- Electrokit SKU to product name: the site search is JavaScript-only; read `"ProductID"` and the name from the `dataLayer` line of product pages, found through `sitemap_products_N.xml` (`robots.txt`). The breadboard page's `SKUS` in `filter/breadboard_page.py` holds the mapping.
- SSI2144 adapters: solder with rosin-core wire only. Stannol Kontakt solder paste leaves a residue that loads the ladder (gain falls as the cutoff comes down, weak or no oscillation; proven 2026-12-02 by a chip soldered without it); isopropyl alcohol removes it only partly. Fine-pitch leads and desoldering braid need a no-clean flux pen. Before any resonance reading check that 100 Hz passes at full level with the cutoff turned down and that U2 pin 1 stays near 0 V (`filter/BREADBOARD.md`, section 2, EKB14 bring-up).
- Write bench readings into `filter/BREADBOARD.md` in the session that takes them, even for a half-finished test (uncommitted is fine): the 2026-12-06 stop point sat only in a session transcript for two days. Bench levels are set and reported in Vrms.
- Breadboard bench notes (two single supplies in series for ±15 V, the DSO1060 meter's limits, mislabelled kit resistors, cutoff from one reading): `filter/BREADBOARD.md`, section 2. Measure every kit resistor before fitting it.
