# AEB 2D scenario viewer

Download `index.html` and double-click it to open in a modern browser. No installation or server is needed. This generated page contains all trajectory data and controls; keep it as one file.

The page replays actual simulator samples. It does not compute physics in JavaScript, and switching testing methods selects scenarios those searches discovered, not a different controller.

Use `python -m aeb_falsification.viewer` from the repository root to regenerate it from corrected final results. Edit `template.html` for UI changes, then regenerate `index.html`.

Thirty-six failure representatives are verified against their saved outcomes. The safe comparison is reconstructed from an evaluated record of the final random-testing run at seed 2000 and budget 100. At 0.05-second sampling each trace contains 201 samples. Infinite TTC is shown as ∞.

Keyboard: Space toggles playback and left/right arrows step samples when no form control is focused. The native time slider also supports arrow keys. Playback pauses when the page is hidden and stops at the final sample.

## Choose a replay

1. Choose **Category**: Safe encounters, Collisions, Unsafe separation, or Unsafe TTC.
2. Choose an example under its testing-method subgroup.
3. Press Play, drag the time slider, or step through individual samples.

The initial view shows a safe encounter. Method, search budget, run/noise seeds,
friction and sensing settings are in **Scenario details and filters**. Event shortcuts
are there too. The **Distance chart** is also collapsible, keeping the main view simple.

Build and check from the repository root:

```bash
python -m aeb_falsification.viewer
MPLBACKEND=Agg python -m unittest discover -s tests -v
node tests/viewer-controls.cjs
```

The control checks exercise all 37 trajectories using a DOM/canvas test harness;
they do not replace browser layout inspection.
