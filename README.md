# GUI Application Suite — Android (Java) & Python Tkinter

Five event-driven GUI applications — two native Android apps and three Python/Tkinter desktop apps — plus a custom automation harness that drives the real applications through scripted interactions and records the animated demos below.

Built for Topic 1 (GUI application programming) of the Communication Networks Laboratory at National Yang Ming Chiao Tung University. The project covers the full arc of interactive application development: widget/event architecture, multi-screen state passing, game logic, input parsing and validation, and persistent user data — and then goes one step further by building a UI test-automation tool that exercises the finished apps end-to-end.

**Author:** Shih-Ting Chen (陳仕廷) · National Yang Ming Chiao Tung University

## Project Demo

Every animation below is a live recording of the actual application, driven automatically by [scripts/record_demos.py](scripts/record_demos.py) — no manual screen capture and no mock-ups.

<table>
  <tr>
    <th>Tic-Tac-Toe — win &amp; tie detection</th>
    <th>Calculator — parsing &amp; error states</th>
  </tr>
  <tr>
    <td valign="top" align="center">
      <img src="assets/demos/lab3_tictactoe.gif" width="380" alt="Tic-Tac-Toe demo" />
    </td>
    <td valign="top" align="center">
      <img src="assets/demos/lab4_calculator.gif" width="230" alt="Calculator demo" />
    </td>
  </tr>
  <tr>
    <td valign="top"><sub>Two complete games. Game one ends with the winning row highlighted in green and a restart dialog; answering <i>Yes</i> resets the board in place. Game two fills the board with no three-in-a-row, and the tie state turns every cell red before the exit dialog. This exercises the full win/tie detector (rows, columns, diagonals) and the restart lifecycle.</sub></td>
    <td valign="top"><sub>Three scripted computations: <code>56+44&nbsp;=&nbsp;100</code>, the negative-operand case <code>-5*3&nbsp;=&nbsp;-15</code> (a leading minus is parsed as a sign, not an operator), and <code>9/0</code>, which lands in an explicit <code>ERROR</code> state instead of crashing. The expression parser splits operands around the first operator and validates both before evaluating.</sub></td>
  </tr>
  <tr>
    <th colspan="2">Login system — registration, persistence, authentication</th>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="assets/demos/lab5_login.gif" width="300" alt="Login system demo" />
    </td>
  </tr>
  <tr>
    <td colspan="2"><sub>A full account lifecycle in one take: a login attempt with an unknown account is caught and declined, the sign-up window registers the account into a pickled key-value store (with masked password entry and confirmation matching), and the second login attempt authenticates successfully against the persisted store.</sub></td>
  </tr>
</table>

## Highlights

- **Five complete applications across two GUI stacks** — Android/Java (`Activity` + XML layouts + listeners) and Python/Tkinter (widget grids, `StringVar` bindings, modal dialogs).
- **Multi-activity Android game with cross-screen state** — a three-activity guessing game that hands the player's identity and best score between screens via `Intent` extras and `Bundle`s, and narrows its hint range `[min, max]` around every guess, so optimal play is a binary search over 1–50.
- **A custom UI test-automation harness** — [scripts/record_demos.py](scripts/record_demos.py) executes each unmodified Tkinter app, instruments its main loop, drives its widgets through scripted interaction sequences, substitutes the blocking message boxes with self-answering dialogs, and encodes DPI-aware screen captures into the GIFs above.
- **Automation that found a real bug** — the harness immediately surfaced a latent `NameError` in the login app (the sign-up window was never closed after a successful registration because `window_signup` wasn't declared global); the fix is a one-line change verified by re-recording the demo.
- **Defensive input handling throughout** — division-by-zero and malformed expressions resolve to a visible `ERROR` state; duplicate account names and mismatched passwords are rejected at registration; the guessing game validates that input stays inside the current range.

## The Applications

| # | Application | Platform | Source | Core techniques |
|---|-------------|----------|--------|-----------------|
| 1 | UI fundamentals demo | Android / Java | [report](reports/Lab1_Basic_Android_Programming.pdf) | Widget binding, click listeners, dynamic text sizing |
| 2 | Number-guessing game | Android / Java | [report](reports/Lab2_Android_Programming.pdf) | Three activities, `Intent`/`Bundle` data flow, adaptive hint range, best-record tracking |
| 3 | Tic-Tac-Toe | Python / Tkinter | [src/Lab3.py](src/Lab3.py) | 3×3 button grid, board-state matrix, win/tie detection with path highlighting |
| 4 | Integer calculator | Python / Tkinter | [src/Lab4.py](src/Lab4.py) | Programmatic button grid, expression parsing, sign handling, error states |
| 5 | Login & registration | Python / Tkinter | [src/Lab5.py](src/Lab5.py) | Two-window flow, pickle-backed account store, password masking & confirmation |

The Android labs follow the course's report-based workflow: their complete, commented Java sources are embedded in the linked PDF reports rather than checked in as project trees.

**Lab 1** wires `TextView`/`Button`/`EditText` widgets to Java listeners: one screen grows and shrinks its text with each button press, another greets the entered user name and resets on demand — the canonical `findViewById` → listener → state-update loop.

**Lab 2** chains three activities into a small game. Activity 1 collects the player's student ID and name and ships them forward as `Intent` extras and a `Bundle`. Activity 2 hides a random number in 1–50 and, after every guess, tightens the advertised `[min, max]` interval around the answer while counting attempts and maintaining a best record across rounds. Activity 3 receives identity and best score through a second `Intent` hop, displays the summary, and loops back to Activity 1 for a fresh game.

**Lab 3** models the board as a 3×3 matrix behind a grid of buttons. Each click writes the current player's mark (`X` or `@`), disables the cell, and runs a detector over all eight winning lines; a win paints the winning path green, a tie paints the board red, and a dialog offers an in-place reset that re-enables and clears every cell.

**Lab 4** builds its 4×4 keypad programmatically from a token list and evaluates `A op B` expressions by locating the first operator, splitting the operands, and validating both sides — with an explicit rule that a leading `-` is a sign on the first operand rather than an operator. Division is integer division, and division by zero or an unparsable expression sets the display to `ERROR`.

**Lab 5** implements account management around a pickled dictionary store. Registration opens a second window with masked password entry, rejects duplicate user names and mismatched confirmations, and persists on success; login verifies against the store and offers to register unknown accounts on the spot.

## Demo Automation Harness

The most technically involved component of the repository is the recorder that produced the demos — effectively a small UI end-to-end test framework for Tkinter:

```text
src/Lab*.py  (unmodified)                 scripts/record_demos.py
┌──────────────────────┐   exec as     ┌────────────────────────────────┐
│  application source  │ ─__main__──▶  │ instrumented tk.Tk.mainloop    │
└──────────────────────┘               │  ├─ Automation: sequential     │
                                       │  │   (delay, action) steps     │
                                       │  ├─ DialogStub: replaces       │
                                       │  │   tkinter.messagebox with   │
                                       │  │   answerable dialogs        │
                                       │  └─ Recorder: DPI-aware        │
                                       │      frame capture (Pillow)    │
                                       └───────────────┬────────────────┘
                                                       ▼
                                              assets/demos/*.gif
```

Design points worth noting:

- **The applications run unmodified.** Each lab script is `exec`-ed as `__main__`; the only injected seam is a temporarily patched `tk.Tk.mainloop` that attaches the recorder, dialog stub, and step scheduler to whatever window the app creates.
- **Blocking dialogs stay blocking.** `tkinter.messagebox` calls are replaced with `Toplevel` dialogs that render the app's real title and message, highlight the scripted answer, and block via `wait_window` — exactly like the native call — while the event loop keeps pumping capture frames.
- **Steps cannot overtake dialogs.** The scheduler only queues step *n+1* after step *n* returns, so a click that opens a modal dialog naturally holds the rest of the script until the dialog resolves.
- **Pixel-accurate capture on Windows.** The process opts into per-monitor DPI awareness so Tkinter window coordinates align with the physical pixels that `PIL.ImageGrab` sees, and captured frames are assembled into optimized GIFs.
- **Isolation for stateful apps.** The login demo runs in a scratch directory with a fresh account store, so recordings are reproducible and never mutate the repository's data.

Re-recording everything takes one command: `python scripts/record_demos.py` (Windows, Pillow required).

## Repository Structure

```text
topic1/
├── README.md
├── assets/
│   └── demos/                  # animated GIFs recorded from the live apps
├── reports/                    # per-lab PDF reports (code, Q&A, analysis)
│   ├── Lab1_Basic_Android_Programming.pdf
│   ├── ...
│   └── docx/                   # editable report sources
├── scripts/
│   └── record_demos.py         # UI automation + GIF recording harness
└── src/
    ├── Lab3.py                 # Tic-Tac-Toe
    ├── Lab4.py                 # integer calculator
    ├── Lab5.py                 # login & registration system
    └── nctu.png                # university emblem shown in the Lab 5 UI
```

Run any desktop app directly: `cd src && python Lab5.py` (Python 3 with Tkinter; Lab 5 additionally needs Pillow).

## Technical Skills Demonstrated

- **Event-driven UI programming** in two ecosystems: Android's listener/activity model in Java and Tkinter's callback/geometry-manager model in Python.
- **Application state design** — cross-activity data transfer with `Intent`/`Bundle`, board-state matrices, interval-narrowing game state, and dictionary-backed persistent stores.
- **Input parsing and validation** — operator/operand splitting with sign disambiguation, range checking, duplicate detection, and user-visible error states instead of crashes.
- **Data persistence** — serialization of user credentials with `pickle`, including empty-file and missing-file recovery paths.
- **UI test automation and instrumentation** — runtime monkey-patching of the Tk main loop and dialog layer, event-loop-safe action scheduling, and automated screen recording; used both to document the apps and to catch a real dialog-lifecycle bug.
- **Windows platform detail work** — per-monitor DPI awareness for pixel-accurate capture, window layering/z-order control, and GIF frame optimization with Pillow.

## Reports

Each lab has a full written report (in Chinese) containing the complete commented source, design Q&A, and a discussion of the implementation:

| Report | Contents |
|--------|----------|
| [Lab 1 — Basic Android Programming](reports/Lab1_Basic_Android_Programming.pdf) | Widget handling, `R.id` binding, XML layout structure, both demo apps' Java sources |
| [Lab 2 — Android Programming](reports/Lab2_Android_Programming.pdf) | Intent filters, the three-activity guessing game's full source and design discussion |
| [Lab 3 — Python GUI Programming](reports/Lab3_Python_GUI_Programming.pdf) | Tic-Tac-Toe implementation and a design sketch for an unbeatable (minimax-style) computer opponent |
| [Lab 4 — Python GUI Programming](reports/Lab4_Python_GUI_Programming.pdf) | Calculator implementation and parsing rules |
| [Lab 5 — Python GUI Programming](reports/Lab5_Python_GUI_Programming.pdf) | Login system implementation, persistence, and validation flows |

## Acknowledgments

Developed within the Communication Networks Laboratory course at National Yang Ming Chiao Tung University; the lab specifications for Topic 1 were provided by the course. All application code, reports, and the demo automation harness are my own work.
