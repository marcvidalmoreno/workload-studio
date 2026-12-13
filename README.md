# Workload Studio prototype

Six-screen concept for imec's AIstack Workload Studio (interview prep, Nov 2026). Started as a
Claude chat artifact (https://claude.ai/artifact/HPwyiq1ASwRGT8Df2R21kH), exported, then unpacked
here so it can be edited and versioned. Sample data only, not an imec product.

![The Runs screen](docs/screenshot.png)

**Live:** https://ai-workload-benchmarking-concept.vercel.app (opens the user guide; the six screens are linked from it)
· **Why it exists:** [about page](https://ai-workload-benchmarking-concept.vercel.app/about)

By Marc Vidal Moreno · [LinkedIn](https://www.linkedin.com/in/marcvidalmoreno) · [GitHub](https://github.com/marcvidalmoreno)

## Work on it

```
python -m http.server 4330 --bind 127.0.0.1
```

- http://localhost:4330/guide.html: user guide (2-minute tour, signs, every screen)
- http://localhost:4330/board.html: all six screens on one page
- http://localhost:4330/screens/Main.dc.html: one screen; links move between screens for real
- Run detail shows the run in its link: `Run.dc.html?run=409` (also `r409`, `p1`); no id means run #412.
  The run data lives in `runs()` in `screens/Run.dc.html`. The one-file build ignores the id (always #412).

Edit `screens/*.dc.html` (plain HTML; `<x-dc>` markup rendered by `shared/dc-runtime.js` with React).

| File | Screen |
|---|---|
| `Main.dc.html` | Runs: live run + queue |
| `Run.dc.html` | Run detail: bottleneck explainer, What-if |
| `Compare.dc.html` | Find hardware: decision-first comparator |
| `Diff.dc.html` | Compare 2 runs |
| `Upload.dc.html` | Checkpoint upload |
| `Trace.dc.html` | Trace timeline |

## One-file build

```
node tools/build.mjs          # dist/workload-studio-prototype.html (self-contained, ~1 MB)
node tools/build.mjs --copy   # also into the resume repo's imec prep folder, with the guide
```

After changing a screen, refresh the guide screenshots (`guide/*.png`) if it looks different.

```
```

The build reuses `source/export.html` (the original export + a local router and fit-to-width
script) and swaps in each screen's markup. `tools/unpack.mjs` was the one-off split; don't rerun
it unless you start again from a new export (it overwrites `screens/`).
