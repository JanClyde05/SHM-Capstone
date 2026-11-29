---
title: SPAN - the engineer's reading of a frequency
type: method-note
project: SHM-Capstone / Claude Build
status: formulas derived and coded; one source's abstract read at its publisher, two through Crossref; the rest confirmed only by web search or not at all
updated: 2026-11-28
tags: [shm-capstone, civil-engineering, natural-frequency, interpretation, sources]
---

# What a bridge engineer does with a measured frequency

The owner asked what civil engineers do with frequency data and for the app to turn a session into something they
would use. This note is the method behind `www/js/engineer.js`, with each source and how far it was checked.

**Rule kept everywhere: the app describes. It never says safe, damaged, or fit for a load.**

## 1. What engineers use a natural frequency for

| Use | In one line | In the app |
| --- | --- | --- |
| Tracking against a baseline | the same structure, the same place, over time: a lasting shift is a reason to look | yes: shift in Hz, per cent and standard deviations |
| Stiffness of a mode | for one mode \(f \propto \sqrt{k/m}\) | yes: \(\Delta k/k \approx 2\,\Delta f/f\) with the mass unchanged |
| Checking a calculation model | a measured first frequency calibrates the stiffness and mass of a model | partly: equivalent beam stiffness when the mass per metre is given |
| Dynamic load allowance | the dynamic part of traffic load depends on where the bridge's first frequency lies against the trucks' own | yes: a note when the peak is in the trucks' band |
| Comfort of people on foot | footbridges are checked against walking pace | no: Buntun is a road bridge |
| Cable force | the tension of a stay or hanger from its frequency | no: not this bridge type |
| Mode shapes, damping, damage location | need several stations, long records and other methods | no: one station |

## 2. The arithmetic in the app

All of it uses the session's own vertical frequency \(f\): the median of ten one-minute windows, then the median of
the three sensors.

Period:

\[ T = \frac{1}{f} \]

Shift against the station's own history (at least three earlier valid sessions, same source):

\[ \Delta f = f - \bar f, \qquad \frac{\Delta f}{\bar f}, \qquad z = \frac{\Delta f}{s} \]

Stiffness equivalent. For one mode \(f = \frac{1}{2\pi}\sqrt{k/m}\), so for a small change with the mass unchanged:

\[ \frac{\Delta k}{k} \approx 2\,\frac{\Delta f}{f} \]

Equivalent simply supported beam of span \(L\), mass per metre \(m\), stiffness \(EI\), first vertical bending mode:

\[ f = \frac{\pi}{2L^2}\sqrt{\frac{EI}{m}} \quad\Rightarrow\quad EI = \frac{4\,m\,L^4 f^2}{\pi^2} \]

Its mid-span sag under its own weight is \(\delta = \frac{5\,m\,g\,L^4}{384\,EI}\). Putting the two together removes \(EI\), \(m\) and \(L\):

\[ f = \frac{\pi}{2}\sqrt{\frac{5g}{384\,\delta}} = \frac{0.5613}{\sqrt{\delta\,[\text{m}]}} = \frac{17.75}{\sqrt{\delta\,[\text{mm}]}}
\quad\Rightarrow\quad \delta = \left(\frac{17.75}{f}\right)^2 \text{ mm} \]

Example with the simulated signal's 2.375 Hz and the 73.02 m span of the twin: \(T = 1/2.375 = 0.421\) s;
\(\delta = (17.75/2.375)^2 = 55.86\) mm; span over sag \(= 73\,020/55.86 = 1307\). (The simulated signal is made up; the numbers only show the arithmetic.)

Rule of thumb for the first vertical frequency of a highway span of \(L\) metres:

\[ f \approx \frac{100}{L} \qquad\text{and}\qquad f \approx 82\,L^{-0.9} \]

For \(L = 73\) m: \(100/73 = 1.37\) Hz and \(82 \times 73^{-0.9} = 1.72\) Hz. The app shows the pair as a range and says
whether the measured peak is of that size, well above it (a higher mode, a stiff truss, or a vehicle), or well below.

## 3. Where each outside statement comes from

| Statement in the app or the paper | Source | Checked how |
| --- | --- | --- |
| About 5 % change of the first frequency within 24 hours on the Alamosa Canyon Bridge | Farrar, C. R., & Doebling, S. W. (1997). *Lessons learned from applications of vibration-based damage identification methods to a large bridge structure*. Los Alamos National Laboratory | **web search, confirmed in summary** (2026-11-28); not read in full |
| 14 to 18 % change over a year on the Z24 bridge | Peeters, B., & De Roeck, G. (2001). One-year monitoring of the Z24-Bridge: environmental effects versus damage events. *Earthquake Engineering & Structural Dynamics, 30*(2), 149-171 | **web search, confirmed in summary**; not read in full |
| Temperature and long-span bridges in general | Zhou, G.-D., & Yi, T.-H. (2014). A summary review of correlations between temperatures and vibration properties of long-span bridges. *Mathematical Problems in Engineering* | found by the search; not read |
| Frequency as a global indicator; state of the art | Moughty, J. J., & Casas, J. R. (2017). A state of the art review of modal-based damage detection in bridges. *Applied Sciences, 7*(5), 510 (open access) | found by the search; not read |
| 226 Swiss bridges tested; a pronounced dynamic response only when the bridge's lowest natural frequency lies in the frequency region of one of the truck's own modes | Cantieni, R. (1983). *Dynamic load tests on highway bridges in Switzerland: 60 years experience of EMPA* (EMPA Report No. 211). <https://www.dora.lib4ri.ch/empa/item/empa:16409> | **abstract read on EMPA's repository page** (2026-11-28); the report itself would not download. The figures "up to 0.7" and "2 to 4 Hz" are from a search summary of a secondary source (Nassif et al.) and are not in the abstract |
| The dynamic amplification factor depends on the maximum span or the natural frequency among many other parameters, and national codes disagree on it | Paultre, P., Chaallal, O., & Proulx, J. (1992). Bridge dynamics and dynamic amplification factors: a review of analytical and experimental findings. *Canadian Journal of Civil Engineering, 19*(2), 260-278 | **abstract read through Crossref**; not read in full |
| The first bending frequency is strongly related to the length of the longest span | Karimi, F., Akbari, R., & Maalek, S. (2022). A simple conceptual model for estimating the first bending natural frequency of bridge superstructures. *Shock and Vibration, 2022*, 1202384 | **abstract read through Crossref**; not read in full |
| "A frequency change alone seldom locates or proves damage" | Salawu, O. S. (1997). Detection of structural damage through changes in frequency: a review. *Engineering Structures, 19*(9), 718-723 | **not confirmed**: the search found the paper, not this conclusion. Read the paper before citing |
| \(f \approx 82\,L^{-0.9}\) and \(f \approx 100/L\) | a third search (2026-11-28) attributes \(f = 95.4\,L^{-0.933}\) to Cantieni (1983), \(f = 82\,L^{-0.9}\) to Tilly (1986), and calls \(100/L\) a common, rougher form; Paultre, Chaallal, & Proulx (1992) is said to repeat them | **not confirmed**: none of the three was read; Cantieni's abstract only says that such a formula was developed. Treat as a rule of thumb; the paper prints no coefficient |
| Trucks bounce on their suspensions at "a few hertz" (band 1.5 to 4.5 Hz in the app) | commonly given from the OECD DIVINE project (1998) | **not confirmed**. The app only uses it to flag "in the band"; the paper should cite it only after it is read |
| 17.75 / \(\sqrt{\delta}\) | derived above from beam theory; the same constant appears in EN 1991-2 | the derivation is checked here; the Eurocode clause was not opened |
| Codes that tie the dynamic allowance to the first frequency (Ontario 1983, Swiss SIA 160) | Deng, L., Yu, Y., Zou, Q., & Cai, C. S. (2015). State-of-the-art review of dynamic impact factors of highway bridges. *Journal of Bridge Engineering, 20*(5) | found by the search; not read |

## 4. What this reading must not be used for

- It is not a load rating and not a condition rating. In the Philippines those belong to the bridge's owner (for
  Buntun Bridge, DPWH) and its inspection system.
- A single station gives no mode shape, so it cannot say which mode a peak belongs to. The "equivalent beam" lines
  hold only if the peak is the first vertical bending mode of the span the node sits on.
- Under traffic the measured peak can be a vehicle's own bounce. That is why the method uses ten windows, a median,
  and traffic groups.

## 5. For the paper

Version 3 of the paper (section 2.2.3 and section 3.10.1) takes from this note only what could be tied to a
source that was read at least in its abstract: the uses of a frequency, the period, the shift against the
station's history and the equivalent stiffness change. It prints no span formula, no band in hertz for trucks,
no "5 %", and neither the equivalent beam nor the sag. What was left out and why:
`Documents/The Real Research Paper/Claude Paper/FLAGS_AND_CHANGES.md`, section V3.3.
