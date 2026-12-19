#!/usr/bin/env python3
"""v4.1 Post-Registration PDF generator. Reads the registered outputs written by
run_v41_prereg.py on seeds 500-599 (calibration 600-699) and the pre-registration
analytic expectation. No simulation is run here."""
import os, io, json, csv, hashlib
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                HRFlowable, KeepTogether, Image as RLImage)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily

_DIR = os.path.dirname(os.path.abspath(__file__))
DOI = '10.5281/zenodo.25388157'
PRE = '10.5281/zenodo.25194501'
V40C = '10.5281/zenodo.25236454'
V40B_POST = '10.5281/zenodo.25177633'
V40B_PRE = '10.5281/zenodo.25147235'
V40_POST = '10.5281/zenodo.25116853'
V40_PRE = '10.5281/zenodo.25037192'
DATE = '2026-12-19'
AUTHOR = 'Won Shik Paik'
PRE_PDF = ('ALP-ttbar_Toy-MC_v4.1_Pre-Registration_Position-Only-Full-and-Two-Stage-Material-Tags-in-'
           'Simplified-LHCb-VELO-Geometry_2026-12-18.pdf')

R = json.load(open(os.path.join(_DIR, 'v41_prereg_results.json')))
AN = json.load(open(os.path.join(_DIR, 'analytic_expectations_v41.json')))
REF = AN['published_reference_L0']
AG = R['aggregate']
PRED = {p['id']: p for p in R['predictions']}
VERDICT = R['overall_verdict']
ROWS = list(csv.DictReader(open(os.path.join(_DIR, 'v41_prereg_per_seed.csv'))))
TIM = list(csv.DictReader(open(os.path.join(_DIR, 'v41_prereg_timing.csv'))))
MD5 = {f: hashlib.md5(open(os.path.join(_DIR, f), 'rb').read()).hexdigest()
       for f in ('v41_prereg_results.json', 'v41_prereg_per_seed.csv', 'v41_prereg_prediction_scorecard.csv',
                 'v41_prereg_timing.csv', 'run_v41_prereg.py', 'fitterm_v41.py', PRE_PDF)}
XG = [0, 25, 50, 100, 200, 400]


def A(v, k, arm='M', x=0):
    return AG[f'var={v},arm={arm},x={x}'][k]


def col(v, k, arm='M', x=0):
    return np.array([float(r[k]) for r in ROWS if r['variant'] == v and r['arm'] == arm and int(r['x']) == x])


def rul(v, arm='M', x=0):
    return col(v, 'ul_pos', arm, x) / col(v, 'ul_full', arm, x)


SEM = lambda a: float(np.std(a, ddof=1) / np.sqrt(len(a)))
dM = rul('L1') - rul('L0')
dT = rul('L1', 'T') - rul('L0', 'T')
TMED = {v: float(np.median(col(v, 't_full'))) for v in ('L0', 'L1')}
BPOS = {v: float((col(v, 'B_full') > 0).mean()) for v in ('L0', 'L1')}
TPOS = float(np.mean([float(t['t_pos_us']) for t in TIM]))
TFULL = float(np.mean([float(t['t_full_us']) for t in TIM]))
NCAND = float(np.mean([float(t['n_cand']) for t in TIM]))

# ── styles (as v4.0b) ──
for name, path in [('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
                   ('DejaVu-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
                   ('DejaVu-Italic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'),
                   ('DejaVu-BoldItalic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf')]:
    pdfmetrics.registerFont(TTFont(name, path))
registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold', italic='DejaVu-Italic', boldItalic='DejaVu-BoldItalic')
FONT, FONTB, FONTI = 'DejaVu', 'DejaVu-Bold', 'DejaVu-Italic'
BLUE = HexColor('#2c5f8a'); GREY = HexColor('#888888'); LTGREY = HexColor('#dddddd')
WHITE = HexColor('#ffffff'); LTYELLOW = HexColor('#fff8e1'); LTGREEN = HexColor('#e8f5e9')
sTitle = ParagraphStyle('T', fontName=FONTB, fontSize=16, leading=20, textColor=BLUE, alignment=TA_CENTER, spaceAfter=4*mm)
sSub = ParagraphStyle('S', fontName=FONT, fontSize=10, leading=13, textColor=GREY, alignment=TA_CENTER, spaceAfter=6*mm)
sSubMain = ParagraphStyle('SM', parent=sSub, fontSize=11, textColor=BLUE)
sH1 = ParagraphStyle('H1', fontName=FONTB, fontSize=13, leading=16, textColor=BLUE, spaceBefore=7*mm, spaceAfter=3*mm, keepWithNext=1)
sH2 = ParagraphStyle('H2', fontName=FONTB, fontSize=11, leading=14, textColor=BLUE, spaceBefore=4*mm, spaceAfter=2*mm, keepWithNext=1)
sBody = ParagraphStyle('B', fontName=FONT, fontSize=9, leading=12, alignment=TA_JUSTIFY, spaceAfter=2*mm)
sBullet = ParagraphStyle('Bu', parent=sBody, leftIndent=6*mm, firstLineIndent=-3*mm, spaceAfter=1.5*mm)
sCap = ParagraphStyle('C', fontName=FONTI, fontSize=8, leading=11.5, textColor=GREY, spaceAfter=3*mm, alignment=TA_JUSTIFY)
sFoot = ParagraphStyle('F', fontName=FONTI, fontSize=7.5, leading=10, textColor=GREY, alignment=TA_CENTER, spaceBefore=3*mm)
sBox = ParagraphStyle('Bx', parent=sBody, backColor=LTYELLOW, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sGreen = ParagraphStyle('G', parent=sBody, backColor=LTGREEN, borderPadding=4, spaceBefore=2*mm, spaceAfter=4*mm)
sTH = ParagraphStyle('TH', fontName=FONTB, fontSize=8, leading=10, textColor=WHITE)
sTD = ParagraphStyle('TD', fontName=FONT, fontSize=8, leading=10, alignment=TA_CENTER)
sTDL = ParagraphStyle('TDL', fontName=FONT, fontSize=8, leading=10, alignment=TA_LEFT)
sTDB = ParagraphStyle('TDB', fontName=FONTB, fontSize=8, leading=10, alignment=TA_CENTER)
RUL, DL, DT = "R<sub>UL</sub>", "Δχ²<sub>L</sub>", "Δχ²<sub>T</sub>"
rhoho = "ρ<super>ho</super>"


def P(t, s=sBody):
    return Paragraph(t, s)


def H(c):
    return [P(x, sTH) for x in c]


def table(h, rows, w):
    t = Table([h] + rows, colWidths=w, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), BLUE), ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                           ('GRID', (0, 0), (-1, -1), 0.4, LTGREY),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, HexColor('#f7f9fc')]),
                           ('TOPPADDING', (0, 0), (-1, -1), 2), ('BOTTOMPADDING', (0, 0), (-1, -1), 2)]))
    return t


def pc(v, d=2):
    return f"{(v - 1) * 100:+.{d}f}%"


# validated default categorical slots 1-3 (light surface)
C1, C2, C3, CG = '#257de0', '#f47230', '#00b894', '#666666'


def fig():
    fig, ax = plt.subplots(1, 3, figsize=(7.4, 2.6), dpi=200)
    a = ax[0]
    xs = np.arange(len(XG))
    for v, arm, c, m, lab in (('L0', 'T', C3, 's', 'L0, arm T (true z)'), ('L1', 'M', C2, '^', 'L1 (no Δχ²$_L$)'),
                              ('L0', 'M', C1, 'o', 'L0, arm M (measured z)')):
        y = [A(v, 'R_UL', arm, x) for x in XG]
        e = [SEM(rul(v, arm, x)) for x in XG]
        a.errorbar(xs, y, yerr=e, fmt=m + '-', color=c, ms=3.2, lw=1.2, capsize=1.5, label=lab)
    a.plot(xs, [A('L2', 'R_UL', 'M', x) for x in XG], 'o', mfc='none', mec=CG, ms=5, mew=0.8, label='L2, arm M (cap)')
    a.axhline(1, color=CG, lw=0.7, ls=':')
    a.set_xticks(xs); a.set_xticklabels([str(x) for x in XG])
    a.set_xlabel('overlay strength x', fontsize=7); a.set_ylabel(r'$R_{UL}=UL_{pos}/UL_{full}$', fontsize=7)
    a.set_title('(a) ordering of P and F', fontsize=7.5, loc='left'); a.legend(fontsize=5.2, frameon=False, loc='upper left')
    a.tick_params(labelsize=6)
    a = ax[1]
    lab = ['L0 M', 'L1 M', 'L0 T']
    so = [A('L0', 'S_full'), A('L1', 'S_full'), A('L0', 'S_full', 'T')]
    sf = [A('L0', 'S_fix'), A('L1', 'S_fix')]
    xb = np.arange(3)
    a.bar(xb - 0.19, so, 0.36, color=C1, label='optimised cut')
    a.bar(xb[:2] + 0.19, sf, 0.36, color=C2, label='fixed λ ≥ 9')
    a.axhline(A('L0', 'S_pos'), color=CG, lw=0.8, ls='--')
    a.text(2.45, A('L0', 'S_pos') + 12, 'P', fontsize=6, color='#191919', ha='right')
    a.set_xticks(xb); a.set_xticklabels(lab, fontsize=6); a.set_ylim(0, 950)
    a.set_ylabel('signal S (weighted)', fontsize=7)
    a.set_title('(b) full-tag signal, x = 0', fontsize=7.5, loc='left'); a.legend(fontsize=5.3, frameon=False, loc='upper left')
    a.tick_params(labelsize=6)
    a = ax[2]
    bo = [A('L0', 'B_full'), A('L1', 'B_full'), A('L0', 'B_full', 'T')]
    be = [SEM(col('L0', 'B_full')), SEM(col('L1', 'B_full')), SEM(col('L0', 'B_full', 'T'))]
    a.bar(xb, bo, 0.5, yerr=be, color=C1, capsize=2, error_kw=dict(lw=0.7))
    a.axhline(2.25, color=CG, lw=0.7, ls=':'); a.text(0.0, 2.3, 'B = 2.25', fontsize=5.3, color='#191919')
    a.set_xticks(xb); a.set_xticklabels(lab, fontsize=6); a.set_ylim(0, 2.6)
    a.set_ylabel('background B (weighted)', fontsize=7)
    a.set_title('(c) full-tag background, x = 0', fontsize=7.5, loc='left'); a.tick_params(labelsize=6)
    for b_ in ax:
        for s in ('top', 'right'):
            b_.spines[s].set_visible(False)
    fig.tight_layout()
    bb = io.BytesIO(); fig.savefig(bb, format='png'); plt.close(fig); bb.seek(0)
    return bb


OUT = os.path.join(_DIR, 'ALP-ttbar_Toy-MC_v4.1_Post-Registration_Position-Only-Full-and-Two-Stage-Material-Tags-'
                   f'in-Simplified-LHCb-VELO-Geometry-Results_{DATE}.pdf')
doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=18*mm, bottomMargin=18*mm,
                        title='ALP-ttbar Toy MC v4.1 Post-Registration', author=AUTHOR)
S = []
S.append(P("ALP → e<super>+</super>e<super>−</super> Toy MC v4.1 — Post-Registration", sTitle))
S.append(P("Position-Only, Full and Two-Stage Material Tags in a Simplified LHCb VELO Geometry, "
           "with Three Variants of the Longitudinal Fit Term — Results", sSubMain))
S.append(P(f"{AUTHOR} (Independent Researcher, Auckland, New Zealand)&nbsp;&nbsp;|&nbsp;&nbsp;DOI: {DOI}"
           f"&nbsp;&nbsp;|&nbsp;&nbsp;{DATE}<br/>Pre-registration: DOI {PRE}", sSub))
S.append(HRFlowable(width="100%", thickness=0.5, color=GREY)); S.append(Spacer(1, 4*mm))

r0, r1, rT0 = A('L0', 'R_UL'), A('L1', 'R_UL'), A('L0', 'R_UL', 'T')
S.append(P("1. Abstract", sH1))
S.append(P(
    f"In the simplified LHCb VELO geometry of v4.0 the position-only material tag (P) gave a slightly lower toy UL "
    f"proxy than the full tag (F) when the fit term used the measured vertex position (arm M). The v4.1 "
    f"pre-registration (DOI {PRE}) asked whether the longitudinal fit term {DL} is responsible, by running the fit "
    f"term as published (L0), without {DL} (L1) and with the band distance capped at 6.25 mm (L2) on the same "
    f"events of 100 new seeds (500–599, calibration 600–699). All three gates passed. The v4.0 ordering replicated "
    f"to four decimal places ({RUL} = {r0:.4f} against the published {REF['M,x=0']['R_UL']:.4f}). Removing {DL} did not close the "
    f"gap but reversed it: {RUL} = {r1:.4f}, so without the longitudinal term the full tag's toy UL proxy is "
    f"{(1 - 1 / r1) * 100:.1f}% lower than that of the position-only tag "
    f"(paired shift {dM.mean():+.4f} ± {SEM(dM):.4f}, positive in every seed). With the true vertex position the "
    f"longitudinal term helps F, but by only {-dT.mean():.3f} in {RUL}; most of F's advantage over P comes from the "
    f"transverse term. The cap changes nothing at x = 0 and at most {max(PRED['D1']['value']):.4f} at x = 400, and "
    f"the two-stage held-out cost stays below 1% up to x = 200."))
S.append(P(
    f"<b>Verdict: {VERDICT}</b> — C1, C3 and C4 confirmed; C2 refuted. Secondary S1, S2 and S4 confirmed; S3 and S5 "
    f"refuted. Diagnostics D1 and D2 confirmed. Under the registered rule C2 measures the size of the gap, so a "
    f"reversal larger than the original gap counts as not closing it. The direction of the shift agrees with the "
    f"hypothesis that the measured-position {DL} costs F its advantage; its size is about "
    f"{dM.mean() / (1 - r0):.0f} times the original gap. In this toy, "
    f"{DL} built from a vertex position with about 1 mm resolution does more harm than good.", sGreen))

S.append(P("Notation", sH2))
nt = [["P, F", "position-only material tag (score λ<sub>pos</sub>); full tag λ = λ<sub>pos</sub> + Δχ²<sub>3D</sub>/2"],
      [f"{DT}, {DL}", "fit-term parts: transverse (opening angle) and longitudinal (distance of z to the nearest material band / σ<sub>z</sub>)"],
      ["L0, L1, L2", f"fit-term variants: as published; {DL} removed; band distance capped at 6.25 mm"],
      ["arm T, M, M0", "fit term from the true z; from the measured z with fit noise; from the measured z without fit noise"],
      ["x", "pile-up overlay strength of the toy (0 … 400)"],
      ["UL", "toy upper-limit proxy max(3, 2√B)/S (lower is better); not a statistical upper limit"],
      [RUL, "UL<sub>pos</sub>/UL<sub>full</sub>; above 1 the full tag is better"],
      [f"{rhoho}(ε*)", "UL<sub>2s</sub>/UL<sub>full</sub> of the two-stage method with the stage-1 threshold set on "
                      "calibration seeds; tables report the cost " + rhoho + " − 1 in %. ε* = 0.98 or 0.97 is the stage-1 "
                      "signal retention"],
      ["f<sub>fit</sub><super>ho</super>", "fraction of conversion candidates passed to the full fit (stage 2)"],
      ["S, B; S<sub>fix</sub>, B<sub>fix</sub>", "weighted signal and background after the optimised cut; after the fixed cut λ ≥ 9"]]
S.append(table(H(["Symbol", "Meaning"]), [[P(a_, sTDB), P(b_, sTDL)] for a_, b_ in nt], [34*mm, 136*mm]))

S.append(P("2. Registration and Execution", sH1))
rows = [["Pre-registration", f"DOI {PRE}, Zenodo record published 2026-12-19 (NZDT); PDF md5 {MD5[PRE_PDF]}; "
                             "archive md5 20df8bb8bfbfa24faaf1477f8cbb66b2"],
        ["Registered runner", f"run_v41_prereg.py md5 {MD5['run_v41_prereg.py']}; fitterm_v41.py md5 "
                              f"{MD5['fitterm_v41.py']} (as archived)"],
        ["Run", f"started 2026-12-18 15:06 UTC (2026-12-19 04:06 NZDT), after publication; runtime "
                f"{R['runtime_s']:.0f} s on 2 cores; spawn workers"],
        ["Seeds", "G0: 250–299 (calibration 300–349); evaluation 500–599, calibration 600–699"],
        ["Outputs (md5)", f"results.json {MD5['v41_prereg_results.json']}; per_seed.csv {MD5['v41_prereg_per_seed.csv']}; "
                          f"scorecard.csv {MD5['v41_prereg_prediction_scorecard.csv']}; timing.csv "
                          f"{MD5['v41_prereg_timing.csv']}"],
        ["Deviations", "none: no code, margin, seed or prediction was changed after publication"]]
S.append(table(H(["Item", "Value"]), [[P(a, sTDL), P(b, sTDL)] for a, b in rows], [34*mm, 136*mm]))
g = R['gates']
S.append(P(
    f"<b>Gates.</b> G0 PASS: variant L0 reproduced all {g['g0']['n_rows']} published v4.0 VELO rows "
    f"({g['g0']['n_mismatches']} mismatches, maximum relative deviation {g['g0']['max_rel_deviation']:g}; L0 identity "
    f"and worker state verified). G1 PASS for L0, L1 and L2 (retention at least ε* in-sample, f<sub>fit</sub> ordered, "
    f"UL bound, held-out thresholds from the calibration seeds, seeds disjoint) and stage 1 identical in all three "
    f"variants. G2 PASS: worst ceiling fraction {g['g2']['worst_fraction']:.2f} (limit 0.05)."))

S.append(P("3. Results", sH1))
rows = []
for v, arm in (('L0', 'M'), ('L1', 'M'), ('L2', 'M'), ('L0', 'T'), ('L1', 'T'), ('L0', 'M0')):
    fx = arm == 'M'
    rows.append([P(f"{v}, {arm}", sTDB), P(f"{A(v, 'R_UL', arm):.4f}", sTD), P(f"{A(v, 'S_full', arm):.0f}", sTD),
                 P(f"{A(v, 'B_full', arm):.2f}", sTD), P(f"{A(v, 'S_pos', arm):.0f}", sTD),
                 P(f"{A(v, 'B_pos', arm):.2f}", sTD), P(f"{A(v, 'S_fix', arm):.0f}" if fx else "–", sTD),
                 P(f"{A(v, 'B_fix', arm):.2f}" if fx else "–", sTD), P(pc(A(v, 'rhoho_0.970', arm)), sTD),
                 P(pc(A(v, 'rhoho_0.980', arm)), sTD), P(f"{A(v, 'ffitho_0.970', arm):.4f}", sTD)])
S.append(table(H(["Variant, arm", RUL, "S<sub>full</sub>", "B<sub>full</sub>", "S<sub>pos</sub>", "B<sub>pos</sub>",
                  "S<sub>fix</sub>", "B<sub>fix</sub>", f"{rhoho}<sub>0.97</sub>", f"{rhoho}<sub>0.98</sub>",
                  "f<sub>fit</sub><super>ho</super>"]), rows,
               [19*mm, 15*mm, 15*mm, 14*mm, 15*mm, 14*mm, 15*mm, 14*mm, 17*mm, 17*mm, 15*mm]))
S.append(P("Table 1. Means over seeds 500–599, x = 0. S and B are weighted yields after the optimised cut (full tag: "
           "S<sub>full</sub>, B<sub>full</sub>; position-only tag: S<sub>pos</sub>, B<sub>pos</sub>) or after the fixed "
           "full-tag threshold λ ≥ 9 (S<sub>fix</sub>, B<sub>fix</sub>, arm M, reported without prediction). Costs are "
           "mean per-seed ratios UL<sub>2s</sub>/UL<sub>full</sub> − 1 at the held-out stage-1 threshold. L1 is the "
           "same in arms T and M because it has no longitudinal term; L2 equals L0 at x = 0.", sCap))
S.append(RLImage(fig(), width=170*mm, height=170*mm * 2.6 / 7.4))
S.append(P("Figure 1. Seeds 500–599. (a) R<sub>UL</sub> over the overlay grid; above 1 the full tag is better. Error "
           "bars are standard errors over 100 seeds; L2 (open circles) lies on L0. (b) Full-tag signal at the "
           "optimised cut and at the fixed threshold λ ≥ 9; the dashed line is the position-only tag. (c) Full-tag "
           "background at the optimised cut; the dotted line marks B = 2.25, below which the UL proxy is 3/S.", sCap))

S.append(P("3.1 Prediction Scorecard", sH2))


def fmt(v):
    if isinstance(v, list):
        return ", ".join(f"{t:.4f}" for t in v)
    return "–" if v is None else f"{v:.4f}"


rows = [[P(p['id'], sTDB), P(p['tier'], ParagraphStyle('ti', parent=sTD, fontSize=7)),
         P(p['criterion'].replace('<', '&lt;').replace('>', '&gt;'), sTDL),
         P(fmt(p['value']), sTDL), P(p['status'], ParagraphStyle('st', parent=sTDB, fontSize=7))] for p in R['predictions']]
S.append(table(H(["ID", "Tier", "Criterion", "Value(s)", "Status"]), rows, [9*mm, 19*mm, 62*mm, 53*mm, 27*mm]))
S.append(P("Table 2. The registered scorecard (v41_prereg_prediction_scorecard.csv), values as written by the runner. "
           "C2 lists R<sub>UL</sub>(L1), R<sub>UL</sub>(L0), |R<sub>UL</sub>(L1) − 1| and |R<sub>UL</sub>(L0) − 1|; C3 "
           "lists L2, L0 and their difference; S3 lists L1, L0 (arm T) and the drop; C4 lists x = 0 … 200; S5 lists "
           "L0, L1, L2; D1 and D2 list x = 0 … 400.", sCap))

rows = []
for x in XG:
    rows.append([P(str(x), sTD)] + [P(v, sTD) for v in (
        f"{A('L0', 'R_UL', 'M', x):.4f}", f"{A('L1', 'R_UL', 'M', x):.4f}", f"{A('L2', 'R_UL', 'M', x):.4f}",
        f"{A('L0', 'R_UL', 'T', x):.4f}", pc(A('L0', 'rhoho_0.970', 'M', x)), pc(A('L1', 'rhoho_0.970', 'M', x)),
        f"{A('L0', 'B_full', 'M', x):.2f}", f"{A('L0', 'ffitho_0.970', 'M', x):.4f}")])
S.append(table(H(["x", f"{RUL} L0 M", f"{RUL} L1", f"{RUL} L2 M", f"{RUL} L0 T", f"{rhoho} L0", f"{rhoho} L1",
                  "B<sub>full</sub> L0", "f<sub>fit</sub><super>ho</super> L0"]), rows,
               [12*mm, 20*mm, 19*mm, 20*mm, 20*mm, 20*mm, 20*mm, 19*mm, 20*mm]))
S.append(P("Table 3. Overlay scan, arm M unless stated, 3% held-out budget. L1 raises R<sub>UL</sub> above L0 at every x, by an "
           "amount that grows with the overlay, as does the advantage of the true-z fit term.", sCap))

S.append(P("4. Interpretation", sH1))
for t in [
    f"<b>C1 — replication.</b> {RUL}(L0, M, x = 0) = {r0:.4f} with a standard error of {SEM(rul('L0')):.4f}, "
    f"against {REF['M,x=0']['R_UL']:.4f} over the 100 published seeds. The agreement to four decimals is within "
    f"the expected fluctuation (per-seed sd {np.std(rul('L0'), ddof=1):.3f}), not a sign of reused seeds: G1 "
    f"checked that seeds 500–699 are disjoint from 50–499.",
    f"<b>C2 refuted — the gap reverses.</b> The pre-registration read the v4.0 result as \"{DL} built from the "
    f"measured position costs F its advantage\" and asked whether removing it brings F back to P "
    f"(|{RUL} − 1| smaller). It brings F well past P: {RUL} rises from {r0:.4f} to {r1:.4f}, and the paired shift "
    f"{dM.mean():+.4f} ± {SEM(dM):.4f} is positive in all 100 seeds. The registered criterion counts a reversal "
    f"larger than the original gap as not closing it, so C2 is refuted as it stands. The direction agrees with "
    f"the hypothesis; the size does not: the measured-position {DL} costs F {r1 - r0:.3f} in {RUL}, more than "
    f"the whole advantage F has over P without it ({r1 - 1:.3f}).",
    f"<b>How the measured {DL} hurts.</b> Without {DL} the full-tag optimum has no background in any seed "
    f"(B<sub>full</sub> = {A('L1', 'B_full'):.2f}) and keeps signal S<sub>full</sub> = {A('L1', 'S_full'):.0f}; with "
    f"it, B<sub>full</sub> = {A('L0', 'B_full'):.2f} (non-zero in {BPOS['L0'] * 100:.0f}% of seeds) and "
    f"S<sub>full</sub> = {A('L0', 'S_full'):.0f}. This pattern is consistent with conversions whose measured "
    f"position falls between bands: they receive a large {DL} and look signal-like, so the optimiser must cut "
    f"harder (median threshold {TMED['L0']:.0f}) and still admits some background. Per-candidate quantities were "
    f"not registered outputs, so this mechanism is an interpretation of the S and B pattern, not a measured result.",
    f"<b>S3 refuted — the transverse term carries most of the separation.</b> With the true vertex position "
    f"(arm T) {DL} raises {RUL} from {r1:.4f} to {rT0:.4f}, a gain of {-dT.mean():.4f} ± {SEM(dT):.4f}, short of the "
    f"0.10 margin. Most of F's advantage over P (that is, {r1 - 1:.3f} of {rT0 - 1:.3f}) already comes from the "
    f"transverse opening-angle term {DT}. The registered expectation that {DL} carries most of it was wrong.",
    f"<b>C3, D1 — the cap is irrelevant.</b> L2 equals L0 at x = 0 to all ten decimals and differs by at most "
    f"{max(PRED['D1']['value']):.4f} at x = 400. The cap acts only on the last "
    f"{AN['fraction_of_fiducial_range_where_cap_acts'] * 100:.1f}% of the range, and there the capped {DL} is still "
    f"large; the harm of the measured {DL} comes from inside the module region, not from its far tail.",
    f"<b>C4, S4 confirmed; S5 refuted — the cost of stage 1 depends on the strength of stage 2.</b> Stage 1 is "
    f"identical in all variants, so the signal it removes is the same; but L1 makes the full tag stronger "
    f"(UL<sub>full</sub> lower), and the same loss then costs more in relative terms: "
    f"{pc(A('L1', 'rhoho_0.970'))} against {pc(A('L0', 'rhoho_0.970'))}, just over the 1% margin of S5.",
    f"<b>D2 and the overlay.</b> Under L0 the sign of {RUL} − 1 changes three times over the grid "
    f"({', '.join(f'{v:.3f}' for v in PRED['D2']['value'])}); at x = 400 F "
    f"is ahead even with the measured position, plausibly because the overlay inflates σ<sub>z</sub> and shrinks the "
    f"measured {DL}. Under L1 and in arm T the advantage of F grows steadily with x (Table 3).",
    f"<b>Fixed threshold and timing (no predictions).</b> At λ ≥ 9 the L0 selection is almost the optimised one "
    f"(S<sub>fix</sub> = {A('L0', 'S_fix'):.0f}); under L1 the same threshold keeps only "
    f"S<sub>fix</sub> = {A('L1', 'S_fix'):.0f}, because without {DL} the scores are smaller and the optimiser moves "
    f"to a median threshold of {TMED['L1']:.0f}. As in v4.0b, conclusions about a selected quantity depend on the "
    f"response of the optimiser. The measured processing time per candidate ({NCAND:,.0f} candidates per seed, "
    f"5 repeats) is {TPOS:.2f} µs for λ<sub>pos</sub> and {TFULL:.2f} µs for the full tag.",
]:
    S.append(P(t, sBody))

S.append(P("5. Possible Implications", sH1))
for t in [
    f"• <b>Resolution-aware longitudinal terms.</b> A longitudinal distance-to-material term computed from a "
    f"reconstructed position whose resolution (about 1 mm here) is comparable to the distance scale (module spacing "
    f"12.5 mm, module half-width 0.65 mm) can lower the sensitivity of a material tag instead of raising it. The "
    f"true-position result shows the information is there ({DL} adds {-dT.mean():.3f} in {RUL}); using it needs a "
    f"term that accounts for the resolution, for example the band profile convolved with σ<sub>z</sub>, as a "
    f"vertex fit propagates its covariance [K1]. This is a statement about the toy's fit term, not about any experiment's vertex fit.",
    f"• <b>A testable expectation for v4.2.</b> If the harm comes from resolution, {RUL}(L0, arm M) should move "
    f"towards the arm-T value ({rT0:.3f}) as σ<sub>z</sub> approaches VELO-like values. The LHCb VELO resolves "
    f"vertices far better than the toy's 1 mm [V1, V5], so the arm-M penalty seen here is expected to shrink there; "
    f"v4.2 can state this as a prediction in its own pre-registration.",
    f"• <b>Material vetoes and categories.</b> Displaced-vertex searches at LHCb reject candidates in material using "
    f"a measured material map [V3, L1]. The v4.1 result shows that the transverse opening-angle information carries "
    f"most of the separation in this toy and that a position-based term is only as good as the position. For the "
    f"v4.0c follow-up, whose near/far categories are also defined from the measured z, category purity will depend on "
    f"σ<sub>z</sub> in the same way.",
    f"• <b>Computing.</b> The full-fit fraction is unchanged ({A('L0', 'ffitho_0.970'):.4f} against "
    f"the registered reference 0.8293887583). The toy's timing ratio c<sub>pos</sub>/c<sub>fit</sub> ≈ "
    f"{TPOS / TFULL:.2f} is far above the break-even 1 − f<sub>fit</sub> ≈ {1 - A('L0', 'ffitho_0.970'):.2f} of "
    f"v4.0, so in the toy's array code the two-stage scheme would save no time. In a real reconstruction the cost of "
    f"a vertex fit is dominated by other steps, so this ratio is not transferable.",
    f"• <b>FCC-ee.</b> Vertex detectors studied for FCC-ee combine much less material with very good resolution "
    f"[F3, F4, F7]. In this toy lighter material reduced the number of conversions but not the share sent to the full "
    f"fit (v4.0b); v4.1 adds that the value of a longitudinal term depends on resolution. Both point to resolution, "
    f"not material alone, as the parameter to scan next.",
    "• <b>Pre-registration practice.</b> C2 was stated as a two-sided gap test (|R<sub>UL</sub> − 1|) because the "
    "pre-registration expected F to move towards P, not past it. The result shows a one-sided criterion on the "
    "direction, with a separate bound on the size, would have matched the mechanism question better. As intended by pre-registration [N1], the refutation "
    "is reported as it stands and the criterion is not re-read after the fact.",
]:
    S.append(P(t, sBullet))

S.append(P("6. Interpretive Limits", sH1))
for t in [
    "• The VELO geometry is the one-dimensional line-of-flight caricature of v4.0 at η = 2 with azimuth averaged; the "
    "fit term is the toy's, not an LHCb vertex fit, and L1 and L2 are diagnostic variants, not analysis proposals.",
    "• The toy's vertex resolution (~1 mm) and its 3.8 T field are inherited from the earlier toy, with one effective "
    "multiple-scattering term rather than per-layer Highland scattering [K2]; the VELO region is nearly field-free and its resolution is much better (v4.2).",
    "• The UL proxy is max(3, 2√B)/S; with B ≤ 2.25 in almost all seeds it is 3/S, so the orderings reflect signal "
    "efficiency at the optimised cut more than background rejection.",
    "• The mechanism in §4 is inferred from seed-level S and B, not from per-candidate distributions, which were not "
    "registered outputs.",
    "• Timing is of the toy's array operations on the run hardware and is not a reconstruction cost.",
    "• Whether these toy-level trends hold in a full chain — Geant4-based simulation [G1] with the experiment's own "
    "tracking and vertex reconstruction (for FCC-ee, the Key4hep software stack [G2]) — is not tested here and would "
    "be required before any statement about detector performance.",
]:
    S.append(P(t, sBullet))

S.append(P("7. Future Directions", sH1))
S.append(P("Plan only: criteria, margins and validation of later studies are fixed in their own pre-registrations. "
           "Order: v4.0c follow-up → v4.2 → later items.", sBox))
S.append(P("7.1 Planned studies", sH2))
for t in [
    f"• <b>v4.0c follow-up — material categories in a joint mass fit (next).</b> The exploratory v4.0c pilot (DOI "
    f"{V40C}) found, after the full-tag cut λ ≥ 9, an expected-limit indicator 7.3% lower for a joint near/far fit "
    "than for a single mass spectrum (one setting, eight seeds, fixed templates, no sampling interval). The idea "
    "follows the rare-decay strategy described by E. Smith [S1] and used in LHCb B → μ<super>+</super>μ<super>−</super> "
    "measurements [L2]: keep candidates of different background level in separate categories and fit them together. "
    "The pre-registered follow-up will freeze the category rule (near if the reconstructed z lies within the band "
    "half-width plus 2σ<sub>z</sub> of any band centre) and the mass bins on calibration seeds, evaluate on a new "
    "unused seed range, use one background model shared by the categories with normalisation and shape variations, "
    "add one non-zero overlay, and report the ratio of expected limits with its precision, together with the "
    "diagnostic with the final full-tag threshold released. In the light of v4.1 it should use L0 as the registered "
    "baseline and report L1 (no measured-position longitudinal term) as a secondary selection, since L1 has no "
    "background after the optimised cut and the category gain may differ.",
    f"• <b>v4.2 — VELO-like response.</b> Vertex resolution of the VELO scale and the nearly field-free region, one "
    f"change at a time, then an η scan. A prediction proposed for its pre-registration: as σ<sub>z</sub> falls, "
    f"{RUL}(L0, arm M) approaches the arm-T value. v4.2 will also show whether the category gain of the v4.0c "
    f"follow-up grows with resolution.",
    "• <b>Resolution-aware longitudinal term.</b> A variant of Δχ²<sub>L</sub> with the band profile convolved with "
    "σ<sub>z</sub>, compared with L0 and L1, after v4.2 has fixed the resolution model.",
    "• <b>Later.</b> A stage-1 score with a cheap kinematic term, to move f<sub>fit</sub> itself; a non-uniform "
    "material change (thinner modules with the foil unchanged, or the reverse) (both from v4.0b); and a combined "
    "material-and-resolution scan towards FCC-ee-like vertex detectors.",
    "• <b>Outside the scope of this series.</b> A full-chain check (Geant4-based simulation with the experiment's "
    "tracking and vertex reconstruction) is not attempted here; it would be needed before any statement about "
    "detector performance. A fast-simulation check, for example the IDEA detector in Key4hep [G2, F7], is a possible "
    "intermediate step for the FCC-ee extension.",
]:
    S.append(P(t, sBullet))
S.append(P("7.2 Relevance to LHCb and FCC-ee", sH2))
for t in [
    "• <b>LHCb.</b> The questions here — what a longitudinal distance-to-material term adds to a material tag, and "
    "whether vertices near material are better categorised than vetoed — are toy versions of choices a displaced "
    "search makes with the VELO material map [V3, L1]. The Upgrade II detector planned for LS4 [V6] will raise the "
    "pile-up; the overlay scan here (x up to 400) is the toy's proxy for that, nothing more. The geometry follows the "
    "Upgrade I VELO [V1, V5] only in outline.",
    "• <b>FCC-ee.</b> Thinner vertex detectors [F3, F4, F7] and tt̄ running at a representative √s ≈ 365 GeV [F1] "
    "make conversions rarer; whether a category fit or a longitudinal term still helps then is a natural extension "
    "once the VELO-based studies are done.",
]:
    S.append(P(t, sBullet))

S.append(P("8. Archived Files", sH1))
S.append(P(
    "This record contains the registered outputs (v41_prereg_results.json, v41_prereg_per_seed.csv, "
    "v41_prereg_prediction_scorecard.csv, v41_prereg_timing.csv, registered_run.log), generate_v41_postreg.py, and "
    "the complete pre-registration package (pre-registration PDF, README_prereg.md, run_v41_prereg.py, "
    "fitterm_v41.py, logic tests and output, analytic expectations, closure and smoke logs, superseded/ first-draft "
    "logs, v4.0b–v3.2 modules and reference data, frozen/), byte-identical to the pre-registration archive. The "
    "registered runner repeats G0 and rewrote v41_prefreeze_closure.json (only its runtime changed, 611.3 s → "
    "653.8 s); the pre-registration file has been restored and the registered G0 record is kept separately as "
    "v41_registered_closure.json. A rerun should be made in a separate unzipped copy, "
    "because the runner overwrites the registered outputs; it should reproduce every per-seed value, but the results "
    "JSON and timing file record run times, so their MD5 can differ. The PDF generators use the DejaVu fonts at their "
    "Linux path."))

S.append(P("9. DOI Chain", sH1))
chain = [("<b>v4.1 post-reg</b>", DOI, f"Fit-term variants — results ({VERDICT}) (this document)"),
         ("v4.1 prereg", PRE, "Position-only, full and two-stage tags with three fit-term variants"),
         ("v4.0c pilot", V40C, "Material categories in a joint dielectron mass fit — exploratory pilot (not pre-registered)"),
         ("v4.0b post-reg", V40B_POST, "FCC-ee-motivated material-budget scan — results (PARTIAL)"),
         ("v4.0b prereg", V40B_PRE, "FCC-ee-motivated material-budget scan in the simplified LHCb VELO geometry"),
         ("v4.0 post-reg", V40_POST, "Two-stage discriminator in a simplified Run 3 LHCb VELO geometry — results (SUPPORTED)"),
         ("v4.0 prereg", V40_PRE, "Two-stage discriminator at a 3% loss budget in a simplified Run 3 LHCb VELO geometry")]
S.append(table(H(["Version", "DOI", "Description"]), [[P(a, sTDB if a.startswith('<b>') else sTD), P(b, sTD), P(c, sTDL)]
                                                       for a, b, c in chain], [28*mm, 50*mm, 92*mm]))

REFS = ["[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
        "[V1] LHCb Collaboration, The LHCb Upgrade I, JINST 19 (2024) P05065, arXiv:2305.10515.",
        "[V3] M. Alexander et al., Mapping the material in the LHCb vertex locator using secondary hadronic interactions, "
        "JINST 13 (2018) P06008, arXiv:1803.07466.",
        "[V5] LHCb VELO Upgrade group, The LHCb VELO Upgrade Module Construction, LHCb-DP-2024-001, arXiv:2404.13615.",
        "[V6] LHCb Collaboration, LHCb Upgrade II Scoping Document, CERN-LHCC-2024-010, LHCb-TDR-026 (2025).",
        "[L1] LHCb Collaboration, Search for A′ → μ<super>+</super>μ<super>−</super> decays, Phys. Rev. Lett. 124 (2020) "
        "041801, arXiv:1910.06926.",
        "[L2] LHCb Collaboration, Evidence for the decay B<super>0</super> → μ<super>+</super>μ<super>−</super> and improved "
        "measurements of the decay B<sub>s</sub><super>0</super> → μ<super>+</super>μ<super>−</super>, arXiv:2611.00230 (2026).",
        "[K1] R. Frühwirth, Application of Kalman filtering to track and vertex fitting, Nucl. Instrum. Meth. A 262 "
        "(1987) 444.",
        "[K2] V. L. Highland, Some practical remarks on multiple scattering, Nucl. Instrum. Meth. 129 (1975) 497; "
        "G. R. Lynch, O. I. Dahl, Approximations to multiple Coulomb scattering, Nucl. Instrum. Meth. B 58 (1991) 6.",
        "[G1] S. Agostinelli et al. (GEANT4 Collaboration), GEANT4 — a simulation toolkit, Nucl. Instrum. Meth. A 506 "
        "(2003) 250.",
        "[G2] Key4hep: a common software stack for future collider experiments, https://key4hep.github.io.",
        "[F1] FCC Collaboration, Future Circular Collider Feasibility Study Report, Volume 1, arXiv:2505.00272 (2025).",
        "[F3] A. Ilg, F. Palla, Design, performance and future prospects of vertex detectors at the FCC-ee, arXiv:2506.02675 (2025).",
        "[F4] A. Ilg, A. Macchiolo, F. Palla, The vertexing challenge at FCC-ee, arXiv:2502.04071 (2025).",
        "[F7] The IDEA detector concept for FCC-ee, arXiv:2502.21223 (2025).",
        "[S1] E. Smith, What monsters are lurking inside quantum loops?, Beyond Standard (beyondstandard.org), 1 December 2026.",
        "[N1] B. A. Nosek, C. R. Ebersole, A. C. DeHaven, D. T. Mellor, The preregistration revolution, Proc. Natl. "
        "Acad. Sci. USA 115 (2018) 2600.",
        f"[I1] {AUTHOR}, v4.0 post-registration, DOI: {V40_POST}. [I2] {AUTHOR}, v4.0b post-registration, DOI: {V40B_POST}. "
        f"[I3] {AUTHOR}, v4.0c exploratory pilot, DOI: {V40C}. [I4] {AUTHOR}, v4.1 pre-registration, DOI: {PRE}."]
S.append(KeepTogether([P("10. References", sH1), P(REFS[0])]))
for r in REFS[1:-1]:
    S.append(P(r))
S.append(KeepTogether([P(REFS[-1]), Spacer(1, 3*mm), HRFlowable(width="100%", thickness=0.5, color=GREY),
                       P(f"Frozen simulation modules unchanged since v3.0 (MD5-verified). Post-registration DOI {DOI}; "
                         f"pre-registration DOI {PRE}.", sFoot)]))
doc.build(S)
print(OUT)
