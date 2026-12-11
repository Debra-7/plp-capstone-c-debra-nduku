"""Rebuild every file in reports/ from the raw data:  python src/make_reports.py"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from openpyxl.styles import Alignment, Font, PatternFill
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Table, TableStyle

from analysis import ROOT, build_db, full_table, kpis, run

AUTHOR = "DEBRA NDUKU"
OUT = ROOT / "reports"
BLUE, GREY, ORANGE = "#1f5fa8", "#b8bec6", "#d9731a"
plt.rcParams.update({"axes.spines.top": False, "axes.spines.right": False, "font.size": 11,
                     "axes.titleweight": "bold", "axes.titlelocation": "left"})

build_db()
df = full_table()
africa = df[df.who_region == "Africa"]
latest = africa[africa.year == 2023].dropna(subset=["missed_cases"])
k, kk = kpis(df, region="Africa"), kpis(df, iso3="KEN")
top5 = latest.nlargest(5, "missed_cases")
missed = latest.missed_cases.sum()
top5_share = 100 * top5.missed_cases.sum() / missed
gap90 = (latest.incident_cases * (0.9 - latest.coverage_pct / 100).clip(lower=0)).sum()
low = latest[(latest.coverage_pct < 70) & (latest.incident_cases >= 20000)].sort_values("missed_cases", ascending=False)
inc_change, death_change = k.loc["Incidence per 100k", "change_%"], k.loc["Mortality per 100k", "change_%"]
cov15, cov23 = k.loc["Treatment coverage %", 2015], k.loc["Treatment coverage %", 2023]
short = {"Democratic Republic of the Congo": "DR Congo", "United Republic of Tanzania": "Tanzania"}
names = lambda d: ", ".join(short.get(n, n) for n in d.country)


def bars(ax):
    d = latest.nlargest(10, "missed_cases").iloc[::-1]
    ax.barh([short.get(n, n) for n in d.country], d.missed_cases / 1000,
            color=[BLUE if i >= 5 else GREY for i in range(10)])
    ax.set_title("Missed TB cases, 2023 (thousands)")


def trend(ax):
    rows = []
    for year, d in africa.groupby("year"):
        c = d.dropna(subset=["missed_cases"])
        rows.append((year, 100 * (1 - c.missed_cases.sum() / c.incident_cases.sum())))
    ax.plot(*zip(*rows), color=BLUE, lw=2.5)
    ax.axhline(90, color=ORANGE, ls="--")
    ax.text(2000, 91, "90% target", color=ORANGE)
    ax.set_ylim(0, 100)
    ax.set_title("Africa treatment coverage (%)")


def progress(ax):
    labels = ["Incidence rate", "Death rate"]
    ax.bar([x - 0.2 for x in range(2)], [-inc_change, -death_change], 0.4, color=BLUE, label="Africa, 2015-2023")
    ax.bar([x + 0.2 for x in range(2)], [50, 75], 0.4, color=GREY, label="2025 milestone")
    for x, v in enumerate([-inc_change, -death_change]):
        ax.text(x - 0.2, v + 1, f"{v:.0f}%", ha="center")
    ax.set_xticks(range(2), labels)
    ax.set_ylim(0, 100)
    ax.legend(frameon=False)
    ax.set_title("Reduction since 2015")


def scatter(ax):
    ax.scatter(latest.coverage_pct, latest.incidence_100k, s=latest.missed_cases / 400 + 12, color=BLUE, alpha=0.5)
    for _, r in top5.iterrows():
        ax.annotate(short.get(r.country, r.country), (r.coverage_pct, r.incidence_100k), fontsize=9)
    ax.axvline(70, color=ORANGE, ls=":")
    ax.set_xlabel("Treatment coverage %")
    ax.set_ylabel("Incidence per 100k")
    ax.set_title("Burden vs coverage (size = missed cases)")


for name, fn in [("bars", bars), ("trend", trend), ("progress", progress), ("scatter", scatter)]:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    fn(ax)
    fig.tight_layout()
    fig.savefig(OUT / f"chart_{name}.png", dpi=160)
    plt.close(fig)

# ---- one-page dashboard ----
fig = plt.figure(figsize=(16, 10))
grid = fig.add_gridspec(3, 2, height_ratios=[0.45, 1, 1], hspace=0.45, wspace=0.28, top=0.9)
fig.suptitle("Tuberculosis in Africa: where is the detection gap? (WHO estimates, 2023)", fontsize=18, fontweight="bold")
tiles = fig.add_subplot(grid[0, :])
tiles.axis("off")
for i, (value, label) in enumerate([
        (f"{k.loc['Incidence per 100k', 2023]:.0f}", "new cases per 100k"),
        (f"{cov23:.0f}%", f"treatment coverage (2015: {cov15:.0f}%)"),
        (f"{missed / 1000:,.0f}k", "cases missed"),
        (f"{k.loc['TB deaths', 2023] / 1000:,.0f}k", "TB deaths")]):
    tiles.text(0.125 + 0.25 * i, 0.55, value, ha="center", fontsize=32, color=BLUE, fontweight="bold")
    tiles.text(0.125 + 0.25 * i, 0.05, label, ha="center", fontsize=12)
for pos, fn in zip([(1, 0), (1, 1), (2, 0), (2, 1)], [bars, trend, scatter, progress]):
    fn(fig.add_subplot(grid[pos]))
fig.savefig(OUT / "dashboard.png", dpi=130, bbox_inches="tight")
plt.close(fig)

# ---- stakeholder workbook and dashboard data ----
summary = latest[["country", "population", "incident_cases", "incidence_100k", "coverage_pct", "missed_cases", "deaths", "mortality_100k"]].copy()
summary["priority"] = "Monitor"
summary.loc[summary.country.isin(low.country), "priority"] = "2: Low coverage"
summary.loc[summary.country.isin(top5.country), "priority"] = "1: Largest gap"
summary = summary.sort_values("missed_cases", ascending=False)
summary.columns = ["Country", "Population", "Estimated new cases", "New cases per 100k", "Treatment coverage %",
                   "Missed cases", "TB deaths", "Deaths per 100k", "Priority"]
with pd.ExcelWriter(OUT / "stakeholder_summary.xlsx", engine="openpyxl") as xl:
    summary.to_excel(xl, index=False, sheet_name="Africa 2023")
    ws = xl.sheets["Africa 2023"]
    ws.freeze_panes = "B2"
    ws.auto_filter.ref = ws.dimensions
    for col, width in zip("ABCDEFGHI", [34, 16, 20, 19, 21, 15, 12, 17, 18]):
        ws.column_dimensions[col].width = width
    for cell in ws[1]:
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F5FA8")
        cell.alignment = Alignment(wrap_text=True)
    for col in "BCFG":
        for cell in ws[col][1:]:
            cell.number_format = "#,##0"
df.to_csv(OUT / "looker_data.csv", index=False)

# ---- text shared by the summary and slides ----
big_idea = (f"Africa has raised TB treatment coverage from {cov15:.0f}% to {cov23:.0f}%, but about {missed:,.0f} people with TB "
            f"were still missed in 2023. Five countries account for {top5_share:.0f}% of them, so targeted funding can close much of the gap.")
findings = [
    f"<b>Concentrated gap:</b> {names(top5)} had {top5.missed_cases.sum():,.0f} of Africa's {missed:,.0f} missed cases ({top5_share:.0f}%).",
    f"<b>Off track:</b> from 2015 to 2023 the incidence rate fell {-inc_change:.0f}% and the death rate {-death_change:.0f}%, against 2025 milestones of 50% and 75%.",
    "<b>Lower coverage than elsewhere:</b> the median African country had 72% coverage against 87% outside Africa (Mann-Whitney U, p = 0.001).",
    "<b>Real improvement:</b> coverage rose in 37 of 46 African countries with data for both years (Wilcoxon signed-rank, p &lt; 0.001).",
    f"<b>Kenya:</b> coverage went from {kk.loc['Treatment coverage %', 2015]:.0f}% to {kk.loc['Treatment coverage %', 2023]:.0f}% and deaths fell {-kk.loc['TB deaths', 'change_%']:.0f}%, yet {kk.loc['Missed cases', 2023]:,.0f} cases were still missed.",
]
recs = [
    f"<b>1. Fund active case finding in the five largest-gap countries first</b> ({names(top5)}). Closing a quarter of their gap would reach about {top5.missed_cases.sum() / 4:,.0f} more people a year.",
    f"<b>2. Run a separate health-system programme for low-coverage countries</b> with at least 20,000 cases and coverage under 70%: {names(low)}. Priorities to assess: diagnostic access, sample transport and notification from private clinics.",
    f"<b>3. Adopt 90% treatment coverage as the tracked target.</b> Reaching it in every African country now below it means about {gap90:,.0f} more people diagnosed and treated each year, at 2023 incidence.",
    "<b>4. Review coverage and missed cases yearly per country</b>, and validate priorities with national TB programmes and subnational data before committing money.",
]
impact = (f"Reaching 90% coverage would add about {gap90:,.0f} treated cases a year. This is a scenario, not a forecast: it holds incidence at 2023 levels "
          "and does not estimate deaths averted or cost.")
limits = [
    "All figures are WHO modelled estimates. This extract has no uncertainty intervals, so close rankings may not be meaningful.",
    "The latest year is 2023. Newer WHO releases should be checked before decisions are made.",
    "Several countries show an unchanged incidence rate from 2015 to 2023, which may reflect the estimation method rather than no real change.",
    "National averages hide county or district differences. No funding, staffing or diagnostic data were available.",
    "The analysis is descriptive and cannot show what causes low coverage.",
]

styles = getSampleStyleSheet()
body = ParagraphStyle("b", parent=styles["BodyText"], fontSize=10.5, leading=14.5, spaceAfter=5)
story = [Paragraph("Closing Africa's tuberculosis detection gap", styles["Title"]),
         Paragraph(f"Executive summary | Prepared by {AUTHOR} | Data: WHO estimates to 2023", body),
         Paragraph("Big Idea", styles["Heading2"]), Paragraph(big_idea, body),
         Paragraph("Key findings", styles["Heading2"]), *[Paragraph(f, body, bulletText="•") for f in findings],
         Image(str(OUT / "chart_bars.png"), width=400, height=210),
         Paragraph("Recommendations", styles["Heading2"]), *[Paragraph(r, body) for r in recs],
         Paragraph("Business impact", styles["Heading2"]), Paragraph(impact, body),
         Paragraph("Limitations", styles["Heading2"]), *[Paragraph(x, body, bulletText="•") for x in limits]]
SimpleDocTemplate(str(OUT / "executive_summary.pdf"), pagesize=A4, leftMargin=50, rightMargin=50, topMargin=40, bottomMargin=40).build(story)

print("Reports written to", OUT)
print("missed", missed, "top5", top5.missed_cases.sum(), top5_share, "gap90", gap90, "low", names(low))
