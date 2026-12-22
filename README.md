# EPC Performance Hub — Multi-Department Power BI Dashboard

A 10-page Power BI report for an **EPC (Engineering, Procurement & Construction) company** that connects
projects, planning, civil execution, finance, procurement, HR, safety, IT & ERP and branding in **one data model**, so a
problem on a site can be traced across every department.

> **All data in this repository is synthetic.** It was generated with Python
> ([`scripts/generate_data.py`](scripts/generate_data.py)) to mirror the structure of real EPC reporting.
> Project names, people, vendors and numbers are invented. No company's data is used.

## Video walkthrough (35 seconds)

[![Watch the 35-second walkthrough](docs/video/demo_thumbnail.jpg)](docs/video/EPC_Performance_Hub_demo.mp4)

Click the image to play [`docs/video/EPC_Performance_Hub_demo.mp4`](docs/video/EPC_Performance_Hub_demo.mp4):
the problem, the Executive, Projects and Finance pages, the other seven departments, and the interactive features.

## Dashboard screenshots

### 1. Executive Overview

Portfolio S-curve, a dynamic insight sentence, site health scores and a cross-department scorecard.

![Executive Overview](docs/screenshots/01_executive_overview.jpg)

### 2. Projects Portfolio

Planned vs actual progress, the SPI vs CPI quadrant and the project register with schedule status.

![Projects Portfolio](docs/screenshots/02_projects_portfolio.jpg)

### 3. Planning & Controls

Earned value trend (PV / EV / AC), milestone status by site and a tracker sorted by delay.

![Planning & Controls](docs/screenshots/03_planning_controls.jpg)

### 4. Civil Execution

Work achieved against plan by activity and by project, and labour planned vs deployed.

![Civil Execution](docs/screenshots/04_civil_execution.jpg)

### 5. Finance & Accounts

Billed vs collected, budget vs actual by cost head, cost overrun by project and receivables.

![Finance & Accounts](docs/screenshots/05_finance_accounts.jpg)

### 6. Procurement & Stores

PO value by material, vendor on-time delivery, delivery trend and stock position.

![Procurement & Stores](docs/screenshots/06_procurement_stores.jpg)

### 7. Human Resources

Budget vs actual headcount, exits by reason, hires by source and a department view.

![Human Resources](docs/screenshots/07_human_resources.jpg)

### 8. EHS & Safety

LTIFR by project, leading indicators (near misses, first aid), man-hours and the site safety register.

![EHS & Safety](docs/screenshots/08_ehs_safety.jpg)

### 9. IT & ERP

Service-desk SLA by project, ERP transactions and adoption, tickets by category and a site IT register.

![IT & ERP](docs/screenshots/09_it_erp.jpg)

### 10. Branding & Marketing

Leads by channel, impressions and engagement rate, bid win rate by source and won value by sector.

![Branding & Marketing](docs/screenshots/10_branding_marketing.jpg)

### Site Deep-Dive (drill-through)

Right-click any site and choose Drill through to see that one site across every department.

![Site Deep-Dive (drill-through)](docs/screenshots/11_site_deep_dive.jpg)

### Slide-out filter panel

Financial year, site, region, project type and department filters, synced across all pages.

![Slide-out filter panel](docs/screenshots/12_filter_panel.jpg)

---

## The business question

Most construction companies report each department separately: Planning has an S-curve, Finance has a cost
sheet, HR has a headcount file, EHS has an incident log. Nobody sees that **the site that is behind schedule
is also the one losing people, getting late material and having more injuries.**

This dashboard puts all of it on one model with shared `Site` and `Date` dimensions, so every page answers the
same question from a different angle: *which projects are at risk, and why?*

In the synthetic data, two sites (Hyperscale Data Centre and Hospital Block) were built to be under stress.
The dashboard surfaces them on every page:

| Signal | Hyperscale Data Centre | Portfolio |
|---|---|---|
| Schedule Performance Index (SPI) | 0.67 | 0.88 |
| Cost Performance Index (CPI) | 0.84 | 0.95 |
| Cost overrun | +31.1% | +9.8% |
| Manpower fill | 73.9% | 87.2% |
| Attrition (annualised) | 29.0% | 23.1% |
| Vendor on-time delivery | 72.4% | 83.3% |
| LTIFR | 2.15 | 0.90 |

## Pages

| # | Page | What it answers |
|---|---|---|
| 1 | **Executive Overview** | Portfolio S-curve, a dynamic one-line insight, composite site health score, cross-department scorecard |
| 2 | **Projects Portfolio** | Planned vs actual progress, SPI vs CPI quadrant, earned value and forecast outturn (EAC) |
| 3 | **Planning & Controls** | Earned value trend (PV / EV / AC), milestone status by site, milestone delay tracker |
| 4 | **Civil Execution** | Planned vs achieved quantities by activity and project, labour planned vs deployed |
| 5 | **Finance & Accounts** | Budget vs actual by cost head, cost overrun by project, billing vs collection, receivables |
| 6 | **Procurement & Stores** | PO value by category, vendor on-time delivery, lead time, stock cover vs reorder level |
| 7 | **Human Resources** | Budget vs actual headcount, hiring by source, time to hire, offer drop, attrition by reason and department |
| 8 | **EHS & Safety** | LTIFR / TRIFR by project, leading indicators (near misses, first aid), safe man-hours since last LTI |
| 9 | **IT & ERP** | Service-desk tickets and SLA compliance by site, ERP adoption and transactions, network uptime, patch compliance, security incidents |
| 10 | **Branding & Marketing** | Impressions and engagement rate, leads and cost per lead by channel, enquiry-to-bid pipeline, win rate by source, won value by sector |
| + | **Site Deep-Dive** (drill-through) | Everything about one site on one page |
| + | **Site hover card** (tooltip page) | Scorecard for the site under the mouse |

### Interactivity and animation

- **Animated page banners with original illustrations.** Each department page has its own gradient header, drawn by a
  DAX SVG measure. It shows the data-as-of month, the worst site for that department (for example `P04 / 0.67`) and one
  extra metric. Each banner also has a line-art illustration drawn in SVG that gently animates: a tower crane whose arm
  swings, an excavator, a delivery truck driving in, Gantt bars growing, a safety shield whose tick draws itself. No
  stock images are used.
- **Slide-out filter panel.** A *Filters* button opens a side panel (financial year, site, region, project type,
  department) and dims the page. Clicking the dimmed area or the close button hides it again. This is built with
  bookmarks, and the slicers are synced across all pages.
- **Chart / table toggle.** The main chart on every page has *Chart* and *Table* buttons that swap the visual for the
  underlying numbers, also using bookmarks.

- **Animated KPI tiles (66, built in DAX).** Every page opens with six tiles drawn by DAX measures that return SVG
  (`dataCategory: ImageUrl`) in an image visual. The number fades and slides in, a 12-month sparkline draws itself and a
  progress ring fills to the current value. It replays whenever a slicer changes. It uses native SVG `<animate>`,
  so it works in standard Power BI with **no custom visuals**.
- **Site hover card.** Hovering any site in a chart shows a report-page tooltip with that site's health score ring
  and six status-coloured metric bars.
- **Site Deep-Dive (drill-through).** Right-click any site and choose *Drill through → Site Deep-Dive* to open a
  one-site view across every department: gradient banner with health ring and schedule status, KPI tiles, S-curve,
  cost heads, headcount and milestones. A back button returns you to where you were.

- **Icon sidebar navigation.** The sidebar is one SVG measure per page: a gradient panel with a logo badge, a line icon
  for each of the 10 departments, and the current page shown as an animated gradient pill. Transparent page-navigation
  buttons sit over each row and light up on hover, so it behaves like a web app menu.
- **Blueprint wallpaper.** Every page background is an original image (blueprint grid with a faint skyline and tower
  crane) that shows in the gaps between cards. It was generated with Python and Pillow, so there are no licensing issues.

The filter panel's slicers are synced across pages.
Red / amber / green colours come from DAX measures, so thresholds are defined once in the model.


## Data model

Star schema: 4 dimension tables, 16 fact tables (about 17,000 rows), and one `KPI` table holding 116 measures in
display folders by department (plus 89 SVG measures that draw the tiles, banners, sidebars and hover card). All relationships are single-direction, many-to-one.

```mermaid
erDiagram
    Site ||--o{ Progress : ""
    Site ||--o{ Milestones : ""
    Site ||--o{ Finance : ""
    Site ||--o{ Billing : ""
    Site ||--o{ Headcount : ""
    Site ||--o{ Recruitment : ""
    Site ||--o{ Attrition : ""
    Site ||--o{ PurchaseOrders : ""
    Site ||--o{ Stock : ""
    Site ||--o{ CivilQuantities : ""
    Site ||--o{ Labour : ""
    Site ||--o{ EHS : ""
    Site ||--o{ ITTickets : ""
    Site ||--o{ ITMonthly : ""
    Department ||--o{ Headcount : ""
    Department ||--o{ Recruitment : ""
    Department ||--o{ Attrition : ""
    Vendor ||--o{ PurchaseOrders : ""
    Date ||--o{ Progress : "MonthStart"
    Date ||--o{ Recruitment : "RaisedDate"
    Date ||--o{ PurchaseOrders : "PODate"
```

`Date` also relates to every other fact table (on `MonthStart`, `ExitDate` or `BaselineDate`) and carries the
Indian financial year (April to March) and quarter.

| Table | Grain |
|---|---|
| Progress | Site × month: planned value, earned value, actual cost (cumulative, ₹ Cr) |
| Milestones | 9 milestones per site with baseline, forecast and delay |
| Finance / Billing | Site × month × cost head budget vs actual; billed, collected, receivable |
| Headcount / Recruitment / Attrition | Site × department × month headcount; one row per requisition; one row per exit |
| Purchase Orders / Stock | One row per PO; site × material × month stock |
| Civil Quantities / Labour | Site × activity × month planned vs achieved quantity; labour planned vs deployed |
| IT Tickets / IT Monthly | One row per service-desk ticket (priority, SLA met); site × month uptime, ERP users, licences, patching |
| Campaigns / Enquiries | Channel × month impressions, engagements, leads, spend; one row per tender enquiry with stage |
| EHS | Site × month man-hours, LTIs, medical treatment cases, first aid, near misses, observations |

## Key DAX patterns

**1. Cumulative snapshot measures (earned value).** Progress values are cumulative, so summing months would be wrong.
The measure takes the latest month in the current filter context:

```dax
Earned Value (Cr) =
VAR m = MAX ( Progress[MonthStart] )
RETURN CALCULATE ( SUM ( Progress[EarnedValueCr] ), Progress[MonthStart] = m )

SPI = DIVIDE ( [Earned Value (Cr)], [Planned Value (Cr)] )
CPI = DIVIDE ( [Earned Value (Cr)], [Actual Cost (Cr)] )
Estimate at Completion (Cr) = DIVIDE ( [Budget at Completion (Cr)], [CPI] )
```

On a monthly line chart, each point evaluates its own month, so the same measure draws the S-curve.

**2. Annualised attrition** that stays correct for any period selected:

```dax
Attrition Rate % =
VAR months = DISTINCTCOUNT ( Headcount[MonthStart] )
RETURN DIVIDE ( [Exits], [Avg Headcount] ) * DIVIDE ( 12, months )
```

**3. Safety frequency rates** per million man-hours (the standard construction measure):

```dax
LTIFR = DIVIDE ( [Lost Time Injuries] * 1000000, SUM ( EHS[ManHours] ) )
```

**4. Averaging ratios when units differ.** Concrete is in m³, steel in MT and formwork in m², so total quantities
can't be added. Achievement is the average of each activity's own ratio:

```dax
Work Achievement % =
AVERAGEX (
    VALUES ( 'Civil Quantities'[Activity] ),
    DIVIDE ( CALCULATE ( SUM ( 'Civil Quantities'[AchievedQty] ) ),
             CALCULATE ( SUM ( 'Civil Quantities'[PlannedQty] ) ) )
)
```

**5. Composite site health score (0–100)** that combines departments, with weights stated openly:
schedule 25%, cost 25%, manpower 15%, supply 15%, safety 20%.

**6. Measure-driven conditional formatting.** Colour measures such as `SPI Colour` and `LTIFR Colour` return hex codes.
Tables and bar charts use them, so the red/amber/green thresholds live in one place.

**7. SVG drawn by DAX.** Each tile measure builds an SVG string. The sparkline takes the last 12 months in the current
filter context, scales them to the tile and joins them into a path:

```dax
VAR pts = ADDCOLUMNS ( TOPN ( 12, FILTER ( VALUES ( 'Date'[MonthStart] ), NOT ISBLANK ( [SPI] ) ),
                              'Date'[MonthStart], DESC ), "@v", [SPI] )
VAR idx = ADDCOLUMNS ( pts, "@i", RANKX ( pts, 'Date'[MonthStart], , ASC, DENSE ) )
VAR spk = CONCATENATEX ( idx, FORMAT ( x, "0.0" ) & " " & FORMAT ( y, "0.0" ), " L ", [@i], ASC )
```

The ring is a circle whose `stroke-dashoffset` animates from the full circumference to `circumference × (1 − value)`.

**8. Dynamic narrative.** `Portfolio Insight` builds the sentence on the Executive page from measures. It finds the
site with the lowest SPI using `TOPN` and responds to the slicers.

## How to open it

1. Install [Power BI Desktop](https://www.microsoft.com/power-bi/desktop) (free, Windows).
2. Clone or download this repository.
3. Open `EPC_Performance_Hub.pbip`.
4. The `DataFolder` parameter defaults to `C:\EPC-Performance-Hub\data\`. Either clone the repo to
   `C:\EPC-Performance-Hub`, or go to **Transform data → Edit parameters** and set `DataFolder` to the full path
   of the `data` folder, ending with `\`. Then click **Refresh**.

To regenerate the data with a different random seed or different sites:

```bash
pip install pandas numpy
python scripts/generate_data.py      # writes CSVs to ./data
```

## Repository structure

```
EPC_Performance_Hub.pbip              Power BI project entry point
EPC_Performance_Hub.SemanticModel/    data model in TMDL (tables, relationships, DAX measures) — readable as text
EPC_Performance_Hub.Report/           report pages and visuals in PBIR (JSON), custom theme
data/                                 16 synthetic CSV files
scripts/generate_data.py              synthetic data generator (pandas / NumPy)
docs/screenshots/                     page screenshots
```

The project uses the **PBIP format**, so the model and every measure can be reviewed in GitHub as plain text.
For example, see [`KPI.tmdl`](EPC_Performance_Hub.SemanticModel/definition/tables/KPI.tmdl) for all measures.

## Tools

Power BI Desktop (PBIP / TMDL / PBIR), DAX, Power Query (M), Python (pandas, NumPy).

## Author

**Omkar Gadhave** · Data Analyst · Pune · [GitHub](https://github.com/OmkarG-Star)
