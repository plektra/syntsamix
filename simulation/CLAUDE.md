# Simulation

ngspice models and results. Each folder has a `run.py` (or netlists), a `results.txt` and a `README.md`.

- `filter/`: SSI2144 behavioural model and gain structure (decisions 12, 50); also the breadboard plan (`BREADBOARD.md`), its schematic, layout and order files; `hpf.py` and `svf.lib`: the 12 dB/oct high-pass study (**[proposed]**, README section "High-pass study").
- `compressor/`: detector and gain computer (decision 89).
- `sidechain/`: sidechain LPF and ducker (decision 90).
- `beat/`: beat LED on the cue bus, a tuning aid (decisions 216, 221).
- `level/`: channel fader law and ducking in the control summer (decisions 72, 97, 102); `balance.py` and `balance-results.txt`: the BALANCE control split (decision 227).
- `cutoff/`: channel cutoff summer with the zener clamp (decision 165).
- `response/`: channel frequency response from the input header to the post-fader node, filter bypassed (decision 249).
- `bus-response/`: the master's bus summers, 20 kHz loss and stability against the feedback capacitor (decision 258).
- `ground-coupling/`: what the channel cards' supply decoupling between the grounds puts on the MAIN bus (decision 259; calculated, no ngspice, needs numpy).
- `input-loop/`: loop from the direct output into the input beside it on J1 (decision 261; calculated, no ngspice).
- `bus-noise/`: noise of the master's bus summers at 4, 8 and 16 channels (calculated, no ngspice).
- `noise-budget/`: system noise from line input to main output (calculated, no ngspice).
- `BENCH.md`: test equipment, leads and clips, how to drive and measure, the bench test plan, soldering and cleaning.

Working knowledge:
- `compressor/run.py` and `sidechain/run.py` share a TL072-like op-amp model (GBW from 53 pF, about ±0.69 mA output current limit).
- `level/run.py` adds an OPA2171-like rail-to-rail model (`rro`). A second script beside a `run.py` cannot `from run import` it once another folder's `run.py` is on the path: load it by file with `importlib` (`level/balance.py`). A diode mixed into a node that sits at a control voltage has its knee follow that voltage: refer the knee to ground and add the result (`balance.py`). The shared `run()` parser reads only `name = value` lines: in a `.control` block, `let x=v(node)` then `print x`.
- AC `.measure` needs `.save v(node)`; `vm()`/`vdb()` give a harmless parse warning. Avoid the node name `in` and the parameter name `sgn` (an ngspice function).
- Record outcomes in the decision files (`docs/decisions/`) and keep `results.txt` in sync with the scripts.
- Electrokit SKU to product name: the site search is JavaScript-only; read `"ProductID"` and the name from the `dataLayer` line of product pages, found through `sitemap_products_N.xml` (`robots.txt`). The breadboard page's `SKUS` in `filter/breadboard_page.py` holds the mapping.
- SSI2144 adapters: solder with rosin-core wire only. Stannol Kontakt solder paste leaves a residue that loads the ladder (gain falls as the cutoff comes down, weak or no oscillation; proven 2026-12-02 by a chip soldered without it); isopropyl alcohol removes it only partly. Fine-pitch leads and desoldering braid need a no-clean flux pen. Before any resonance reading check that 100 Hz passes at full level with the cutoff turned down and that U2 pin 1 stays near 0 V (`filter/BREADBOARD.md`, section 2, EKB14 bring-up).
- Write bench readings into `filter/BREADBOARD.md` in the session that takes them, even for a half-finished test (uncommitted is fine): the 2026-12-06 stop point sat only in a session transcript for two days. Bench levels are set and reported in Vrms.
- Ladder resonance on the bench: read k from the bass drop 1/(1 + k), well below the cutoff; the peak height misleads (1/(4 − k) holds only exactly at the cutoff, and the hot-driven ladder compresses its peak: +0.5 dB at 0.5 Vrms against +2.5 dB at 0.1 Vrms, test 3). A reading that fits neither its neighbours nor the simulation gets repeated before it is interpreted (a loose Dupont lead on an off-board pot gave one).
- Ladder cutoff from a response on the scope: the 4-pole's cutoff is where the output is a quarter of the passband (−12 dB); the −3 dB point sits at 0.435 of it (5 kHz for a 12 kHz cutoff). Set RV1 by its wiper voltage on the meter (0 V is the reference point), not by eye. Give the user one step and one target reading at a time.
- Dupont leads on the off-board pots RV1/RV2 lose contact (test 3, and 2026-12-13: the oscillation drifted 240 cents and its level breathed until the leads were wiggled): solder pot leads. A frequency that moves while pin 15 holds still is a contact or Q-current fault, not the chip.
- V/oct on the soldered EKB14: the summer feedback cannot be measured power-off (RV1, the supply diodes and the R9/1k leg sit in parallel); read the chip's mV/oct from the pin 15 step over a 1 V/oct-trimmed span, with RV1's wiper at 0 V so RV5 does not move the 0 V point, and stay below about 1 kHz at the top (the sag starts there).
- Compare chips at one untouched RV5 setting by the same method (octaves over 3 V and the pin 15 step); a raw meter resistance against a calculated one gave a false 6 % difference (2026-12-13, corrected 2026-12-17). Read frequencies with the meter off pin 15. Check a pot's wiper at both stops after soldering its leads (RV2 lost 1.4 V inside the pot).
- SSI2144 low-cutoff dropout (test 13, 2026-12-26): it sets in as a snap of the output's DC level at about +190 mV on the frequency pin, and the recovery takes time (85 s at +165 mV, 13 s at +140 mV), so a sweep that does not wait shows a false low recovery threshold. Step slowly, approach each point from one side, and time the recovery at a fixed pin voltage.
- HPF study (`filter/hpf.py`, decision 220): judge a self-oscillating state-variable filter by where its net damping crosses zero on the wiper's voltage axis; gain errors, temperature and rail errors are then all shifts along that axis. A limiter belongs on the band-pass output (into integrator 1's cell): from the high-pass output it distorts the whole passband. Near the onset the oscillation needs about 2500 cycles to settle. `hpf.py` alone leaves the ladder columns empty: write `results.txt` from `run.py`.
- In a worktree session heredocs and compound shell commands are refused: write exploration scripts to the job's tmp folder with the Write tool and run them as one plain `python3 <file>` command.
- Datasheets and Electrokit: the Read tool cannot open PDFs here (no pdftoppm); extract text or render pages with `uv run --with pymupdf python -I <script> <pdf>`, scripts and output in the job's tmp folder. Downloading Electrokit's eight product sitemaps takes over two minutes: run it in the background. Electrokit has no leaded C0G above 820 pF (film, polystyrene or polypropylene instead).
- Breadboard bench notes (two single supplies in series for ±15 V, the DSO1060 meter's limits, mislabelled kit resistors, cutoff from one reading): `filter/BREADBOARD.md`, section 2. Measure every kit resistor before fitting it.
