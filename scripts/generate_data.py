"""Synthetic data generator for the EPC Enterprise Performance Dashboard.

Every value is fake. Site names, people, vendors and numbers are invented
so the project can be published publicly. The structure mirrors what an
Indian EPC / construction company tracks across departments.

Run:  python generate_data.py  -> writes CSVs into ./data
"""
from __future__ import annotations

import os
from datetime import date

import numpy as np
import pandas as pd

RNG = np.random.default_rng(42)
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
os.makedirs(OUT, exist_ok=True)

DATA_START = pd.Timestamp("2024-04-01")
DATA_END = pd.Timestamp("2026-11-30")  # last complete month

# --------------------------------------------------------------------------
# Dimensions
# --------------------------------------------------------------------------
# health: 1.0 = on track; lower = troubled site (drives the cross-department story)
SITES = [
    # code, name, city, region, type, contract value (Cr), start, planned end, health
    ("P01", "Metro Car Depot", "Nagpur", "Central", "Infrastructure", 410, "2024-04-01", "2026-09-30", 0.97),
    ("P02", "Port Warehouse Complex", "Navi Mumbai", "West", "Industrial", 285, "2024-06-01", "2027-06-30", 0.92),
    ("P03", "Pharma API Plant", "Ahmedabad", "West", "Industrial", 360, "2024-09-01", "2027-12-31", 1.00),
    ("P04", "Hyperscale Data Centre", "Hyderabad", "South", "Commercial", 520, "2024-07-01", "2027-09-30", 0.78),
    ("P05", "Residential Towers A-C", "Pune", "West", "Residential", 240, "2024-04-01", "2026-06-30", 1.02),
    ("P06", "Logistics Park", "Chakan", "West", "Industrial", 175, "2025-01-01", "2027-12-31", 0.95),
    ("P07", "Hospital Block", "Nashik", "West", "Institutional", 195, "2025-04-01", "2028-03-31", 0.88),
    ("P08", "Solar Substation", "Solapur", "Central", "Power", 130, "2025-07-01", "2027-03-31", 1.01),
]
PMS = ["R. Kulkarni", "A. Deshmukh", "S. Iyer", "V. Reddy", "N. Joshi", "K. Patil", "M. Shaikh", "P. Nair"]

dim_site = pd.DataFrame(
    [
        dict(
            SiteKey=i + 1,
            SiteCode=s[0],
            SiteName=s[1],
            City=s[2],
            Region=s[3],
            ProjectType=s[4],
            ContractValueCr=s[5],
            StartDate=s[6],
            PlannedEndDate=s[7],
            ProjectManager=PMS[i],
        )
        for i, s in enumerate(SITES)
    ]
)
HEALTH = {i + 1: s[8] for i, s in enumerate(SITES)}

DEPTS = [
    ("HR", "Human Resources", "Support"),
    ("PRJ", "Projects", "Core"),
    ("FIN", "Finance & Accounts", "Support"),
    ("PRC", "Procurement & Stores", "Support"),
    ("CIV", "Civil Execution", "Core"),
    ("PLN", "Planning & Controls", "Core"),
    ("EHS", "EHS & Safety", "Core"),
    ("QA", "Quality Assurance", "Core"),
    ("MEP", "MEP Services", "Core"),
]
dim_dept = pd.DataFrame(
    [dict(DeptKey=i + 1, DeptCode=d[0], Department=d[1], Function=d[2]) for i, d in enumerate(DEPTS)]
)
DEPT_KEY = {d[0]: i + 1 for i, d in enumerate(DEPTS)}
# share of site headcount by department (staff, excluding subcontract labour)
DEPT_MIX = {"HR": 0.03, "PRJ": 0.12, "FIN": 0.05, "PRC": 0.07, "CIV": 0.33, "PLN": 0.06, "EHS": 0.08, "QA": 0.08, "MEP": 0.18}

months = pd.date_range(DATA_START, DATA_END, freq="MS")
dim_date = pd.DataFrame({"Date": pd.date_range(DATA_START, "2028-12-31", freq="D")})
dim_date["Year"] = dim_date.Date.dt.year
dim_date["MonthNo"] = dim_date.Date.dt.month
dim_date["MonthName"] = dim_date.Date.dt.strftime("%b")
dim_date["MonthYear"] = dim_date.Date.dt.strftime("%b-%y")
dim_date["MonthStart"] = dim_date.Date.dt.to_period("M").dt.to_timestamp()
dim_date["MonthIndex"] = (dim_date.Year - 2024) * 12 + dim_date.MonthNo
# Indian financial year: Apr-Mar
fy_start = np.where(dim_date.MonthNo >= 4, dim_date.Year, dim_date.Year - 1)
dim_date["FinancialYear"] = ["FY" + str(y)[2:] + "-" + str(y + 1)[2:] for y in fy_start]
dim_date["FYQuarter"] = "Q" + (((dim_date.MonthNo - 4) % 12) // 3 + 1).astype(str)
dim_date["FYMonthNo"] = ((dim_date.MonthNo - 4) % 12) + 1


def active_months(site_row) -> pd.DatetimeIndex:
    start = pd.Timestamp(site_row.StartDate)
    return months[months >= start]


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


# --------------------------------------------------------------------------
# Planning: S-curve progress + earned value  (Projects / Planning pages)
# --------------------------------------------------------------------------
progress_rows = []
for s in dim_site.itertuples():
    h = HEALTH[s.SiteKey]
    start, end = pd.Timestamp(s.StartDate), pd.Timestamp(s.PlannedEndDate)
    dur = (end.year - start.year) * 12 + end.month - start.month + 1
    bac = s.ContractValueCr * 0.82  # budget at completion (cost), Cr
    actual_pct = 0.0
    for m in active_months(s):
        t = ((m.year - start.year) * 12 + m.month - start.month + 1) / dur
        planned = 1 / (1 + np.exp(-10 * (min(t, 1.15) - 0.5)))  # logistic S-curve
        planned = clamp((planned - 0.0067) / (0.9933 - 0.0067), 0, 1)
        target = planned * (h ** 1.6 if h < 1 else min(h, 1.03))
        actual_pct = clamp(max(actual_pct, target + RNG.normal(0, 0.008)), 0, 1)
        ev = bac * actual_pct
        cost_factor = 1 + (1 - h) * 0.9 + RNG.normal(0, 0.01)  # troubled sites overspend
        progress_rows.append(
            dict(
                SiteKey=s.SiteKey,
                MonthStart=m.date(),
                PlannedProgressPct=round(planned, 4),
                ActualProgressPct=round(actual_pct, 4),
                PlannedValueCr=round(bac * planned, 2),
                EarnedValueCr=round(ev, 2),
                ActualCostCr=round(ev * cost_factor, 2),
                BudgetAtCompletionCr=round(bac, 2),
            )
        )
fact_progress = pd.DataFrame(progress_rows)

MILESTONES = [
    ("Site Mobilisation", 0.03),
    ("Excavation Complete", 0.12),
    ("Foundation Complete", 0.25),
    ("Superstructure 50%", 0.45),
    ("Superstructure Complete", 0.62),
    ("MEP Rough-in Complete", 0.75),
    ("Finishes Complete", 0.88),
    ("Testing & Commissioning", 0.96),
    ("Handover", 1.00),
]
ms_rows = []
for s in dim_site.itertuples():
    h = HEALTH[s.SiteKey]
    start, end = pd.Timestamp(s.StartDate), pd.Timestamp(s.PlannedEndDate)
    span = (end - start).days
    for j, (name, frac) in enumerate(MILESTONES):
        baseline = start + pd.Timedelta(days=int(span * frac))
        slip = max(0, int(RNG.normal((1 - h) * 160 * frac + 4, 10)))
        if h > 1:
            slip = max(0, slip - 12)
        forecast = baseline + pd.Timedelta(days=slip)
        if forecast <= DATA_END:
            status, actual = ("Completed On Time" if slip <= 7 else "Completed Late"), forecast.date()
        elif baseline <= DATA_END:
            status, actual = "Delayed", None
        else:
            status, actual = ("At Risk" if slip > 30 else "On Track"), None
        ms_rows.append(
            dict(
                MilestoneID=f"{s.SiteCode}-M{j + 1:02d}",
                SiteKey=s.SiteKey,
                Milestone=name,
                Sequence=j + 1,
                BaselineDate=baseline.date(),
                ForecastDate=forecast.date(),
                ActualDate=actual,
                DelayDays=slip,
                Status=status,
            )
        )
fact_milestones = pd.DataFrame(ms_rows)

# --------------------------------------------------------------------------
# Finance: budget vs actual by cost head + billing & collections
# --------------------------------------------------------------------------
COST_HEADS = [("Material", 0.42), ("Subcontract", 0.24), ("Labour", 0.14), ("Plant & Machinery", 0.10), ("Site Overheads", 0.10)]
fin_rows, bill_rows = [], []
prog = fact_progress.set_index(["SiteKey", "MonthStart"])
for s in dim_site.itertuples():
    h = HEALTH[s.SiteKey]
    prev_pv = prev_ac = prev_ev = 0.0
    receivable = 0.0
    for m in active_months(s):
        r = prog.loc[(s.SiteKey, m.date())]
        pv_m, ac_m, ev_m = r.PlannedValueCr - prev_pv, r.ActualCostCr - prev_ac, r.EarnedValueCr - prev_ev
        prev_pv, prev_ac, prev_ev = r.PlannedValueCr, r.ActualCostCr, r.EarnedValueCr
        for head, share in COST_HEADS:
            over = (1 - h) * (1.6 if head in ("Material", "Plant & Machinery") else 0.8)
            budget = max(ev_m, 0.04) * share  # budgeted cost of work performed
            actual = max(ac_m, 0.04) * share * (1 + over * 0.3 + RNG.normal(0, 0.04))
            fin_rows.append(dict(SiteKey=s.SiteKey, MonthStart=m.date(), CostHead=head, BudgetCr=round(budget, 3), ActualCr=round(max(actual, 0), 3)))
        billed = ev_m / 0.82 * RNG.uniform(0.9, 1.05)  # revenue billed on earned value
        receivable += billed
        collect_rate = clamp(0.78 * h + RNG.normal(0, 0.05), 0.4, 0.98)
        collected = receivable * collect_rate * 0.30
        receivable -= collected
        bill_rows.append(dict(SiteKey=s.SiteKey, MonthStart=m.date(), BilledCr=round(billed, 3), CollectedCr=round(collected, 3), ReceivableCr=round(receivable, 3)))
fact_finance = pd.DataFrame(fin_rows)
fact_billing = pd.DataFrame(bill_rows)

# --------------------------------------------------------------------------
# HR: headcount, recruitment, attrition
# --------------------------------------------------------------------------
hc_rows = []
for s in dim_site.itertuples():
    h = HEALTH[s.SiteKey]
    peak = int(s.ContractValueCr * 0.55)  # staff headcount at peak
    for m in active_months(s):
        p = prog.loc[(s.SiteKey, m.date())]
        intensity = 0.35 + 0.65 * np.sin(np.pi * clamp(p.PlannedProgressPct, 0.02, 0.98))
        for code, share in DEPT_MIX.items():
            budget = max(1, round(peak * intensity * share))
            fill = clamp(RNG.normal(0.93 * (h ** 0.8), 0.04), 0.6, 1.02)
            hc_rows.append(dict(SiteKey=s.SiteKey, DeptKey=DEPT_KEY[code], MonthStart=m.date(), BudgetHeadcount=budget, ActualHeadcount=max(0, round(budget * fill))))
fact_headcount = pd.DataFrame(hc_rows)

DESIGNATIONS = {
    "HR": ["HR Executive", "Site HR Officer"],
    "PRJ": ["Project Engineer", "Sr. Project Engineer", "Project Manager"],
    "FIN": ["Site Accountant", "Billing Engineer"],
    "PRC": ["Purchase Officer", "Store Keeper"],
    "CIV": ["Site Engineer", "Sr. Site Engineer", "Supervisor", "Foreman"],
    "PLN": ["Planning Engineer", "QS Engineer"],
    "EHS": ["Safety Officer", "Safety Steward"],
    "QA": ["QA/QC Engineer", "Lab Technician"],
    "MEP": ["Electrical Engineer", "HVAC Engineer", "Plumbing Engineer"],
}
SOURCES = ["Naukri", "Employee Referral", "Consultant", "LinkedIn", "Walk-in", "Internal Transfer"]
SRC_P = [0.34, 0.2, 0.18, 0.14, 0.08, 0.06]
rec_rows = []
req = 0
hc_sorted = fact_headcount.sort_values(["SiteKey", "DeptKey", "MonthStart"])
for (sk, dk), g in hc_sorted.groupby(["SiteKey", "DeptKey"]):
    h = HEALTH[sk]
    code = DEPTS[dk - 1][0]
    prev = 0
    for r in g.itertuples():
        need = max(0, r.BudgetHeadcount - prev) + RNG.poisson(0.35 * r.BudgetHeadcount / 20 + 0.2)
        prev = r.BudgetHeadcount
        for _ in range(int(need)):
            req += 1
            raised = pd.Timestamp(r.MonthStart) + pd.Timedelta(days=int(RNG.integers(0, 27)))
            source = RNG.choice(SOURCES, p=SRC_P)
            tth = int(clamp(RNG.gamma(4, 9 / (h ** 1.5)), 8, 140))  # days to hire
            offer = raised + pd.Timedelta(days=int(tth * 0.7))
            join = raised + pd.Timedelta(days=tth)
            drop = RNG.random() < (0.10 + (1 - h) * 0.35)
            if join > DATA_END and offer > DATA_END:
                status, offer_d, join_d = "Open", None, None
            elif drop:
                status, offer_d, join_d = "Offer Dropped", offer.date(), None
            elif join > DATA_END:
                status, offer_d, join_d = "Offered", offer.date(), None
            else:
                status, offer_d, join_d = "Joined", offer.date(), join.date()
            cvs = int(RNG.integers(6, 40))
            rec_rows.append(
                dict(
                    RequisitionID=f"RQ{req:05d}",
                    SiteKey=sk,
                    DeptKey=dk,
                    Designation=RNG.choice(DESIGNATIONS[code]),
                    Source=source,
                    RaisedDate=raised.date(),
                    OfferDate=offer_d,
                    JoinDate=join_d,
                    Status=status,
                    CVsScreened=cvs,
                    Interviewed=int(cvs * RNG.uniform(0.15, 0.4)),
                    CostPerHireK=round(float({"Consultant": 62, "Naukri": 14, "LinkedIn": 18}.get(source, 6) * RNG.uniform(0.7, 1.3)), 1),
                )
            )
fact_recruitment = pd.DataFrame(rec_rows)
fact_recruitment = fact_recruitment[pd.to_datetime(fact_recruitment.RaisedDate) <= DATA_END]

REASONS = ["Better Salary", "Relocation / Family", "Career Growth", "Project Closure", "Work Pressure", "Higher Studies", "Terminated"]
att_rows = []
ex = 0
for r in fact_headcount.itertuples():
    h = HEALTH[r.SiteKey]
    monthly_rate = 0.017 + (1 - h) * 0.05
    n = RNG.binomial(max(r.ActualHeadcount, 0), monthly_rate)
    for _ in range(n):
        ex += 1
        reason_p = np.array([0.30, 0.15, 0.17, 0.10, 0.12 + (1 - h) * 0.6, 0.06, 0.10])
        att_rows.append(
            dict(
                ExitID=f"EX{ex:05d}",
                SiteKey=r.SiteKey,
                DeptKey=r.DeptKey,
                ExitDate=(pd.Timestamp(r.MonthStart) + pd.Timedelta(days=int(RNG.integers(0, 28)))).date(),
                ExitReason=RNG.choice(REASONS, p=reason_p / reason_p.sum()),
                TenureMonths=int(clamp(RNG.gamma(2.2, 9), 1, 120)),
                Regretted=bool(RNG.random() < 0.38),
            )
        )
fact_attrition = pd.DataFrame(att_rows)

# --------------------------------------------------------------------------
# Procurement & Stores
# --------------------------------------------------------------------------
VENDORS = [
    ("V01", "Shree Cement Traders", "Cement"),
    ("V02", "Deccan Steel Corp", "Reinforcement Steel"),
    ("V03", "Konkan RMC Supplies", "Ready-Mix Concrete"),
    ("V04", "Sahyadri Aggregates", "Aggregates & Sand"),
    ("V05", "Volt Cables & Switchgear", "Electrical"),
    ("V06", "AirFlow HVAC Systems", "HVAC"),
    ("V07", "PipeLine Plumbing Co.", "Plumbing"),
    ("V08", "Formtech Shuttering", "Formwork"),
    ("V09", "Bharat Plant Hire", "Plant & Machinery"),
    ("V10", "Western Steel Structures", "Structural Steel"),
    ("V11", "Prime Finishes", "Finishes"),
    ("V12", "SafeGuard PPE Supplies", "Safety & PPE"),
]
dim_vendor = pd.DataFrame([dict(VendorKey=i + 1, VendorCode=v[0], VendorName=v[1], Category=v[2]) for i, v in enumerate(VENDORS)])
VENDOR_RELIABILITY = RNG.uniform(0.75, 0.97, len(VENDORS))
CAT_VALUE = {"Cement": 0.35, "Reinforcement Steel": 1.1, "Ready-Mix Concrete": 0.6, "Aggregates & Sand": 0.2, "Electrical": 0.9, "HVAC": 1.4,
             "Plumbing": 0.4, "Formwork": 0.3, "Plant & Machinery": 0.5, "Structural Steel": 1.2, "Finishes": 0.45, "Safety & PPE": 0.05}
po_rows = []
po = 0
for f in fact_finance[fact_finance.CostHead.isin(["Material", "Plant & Machinery"])].groupby(["SiteKey", "MonthStart"]).ActualCr.sum().reset_index().itertuples():
    h = HEALTH[f.SiteKey]
    n_po = max(1, int(RNG.poisson(6 + f.ActualCr * 1.4)))
    for _ in range(n_po):
        po += 1
        vk = int(RNG.integers(1, len(VENDORS) + 1))
        cat = VENDORS[vk - 1][2]
        po_date = pd.Timestamp(f.MonthStart) + pd.Timedelta(days=int(RNG.integers(0, 27)))
        promised = int(RNG.integers(7, 35))
        late = RNG.random() > VENDOR_RELIABILITY[vk - 1] * (h ** 0.7)
        actual_days = promised + (int(RNG.gamma(2, 6)) if late else -int(RNG.integers(0, 4)))
        delivered = po_date + pd.Timedelta(days=actual_days)
        status = "Delivered" if delivered <= DATA_END else "Pending"
        value_l = round(CAT_VALUE[cat] * 100 * RNG.lognormal(0, 0.5) / 10, 2)  # lakhs
        po_rows.append(
            dict(
                PONumber=f"PO{po:06d}",
                SiteKey=f.SiteKey,
                VendorKey=vk,
                Category=cat,
                PODate=po_date.date(),
                RequiredDate=(po_date + pd.Timedelta(days=promised)).date(),
                DeliveryDate=delivered.date() if status == "Delivered" else None,
                POValueLakh=value_l,
                Status=status,
                QualityRejectionPct=round(float(clamp(RNG.gamma(1.2, 1.2) * (1.6 - h), 0, 15)), 2),
            )
        )
fact_po = pd.DataFrame(po_rows)

# stock position at month end (stores)
MATERIALS = [("Cement", "Bags", 380), ("Reinforcement Steel", "MT", 62000), ("Aggregates & Sand", "Cum", 1400), ("Structural Steel", "MT", 78000), ("Electrical", "Lot", 85000)]
stock_rows = []
for s in dim_site.itertuples():
    h = HEALTH[s.SiteKey]
    for m in active_months(s):
        for mat, unit, rate in MATERIALS:
            consumption = RNG.uniform(200, 900) * (s.ContractValueCr / 300)
            cover = clamp(RNG.normal(14 * h, 4), 1, 30)  # days of stock
            stock_rows.append(dict(SiteKey=s.SiteKey, MonthStart=m.date(), Material=mat, Unit=unit,
                                   MonthlyConsumption=round(consumption, 1), ClosingStock=round(consumption / 30 * cover, 1),
                                   StockValueLakh=round(consumption / 30 * cover * rate / 1e5 * (1 if unit != "Bags" else 1), 2),
                                   ReorderLevel=round(consumption / 30 * 7, 1)))
fact_stock = pd.DataFrame(stock_rows)

# --------------------------------------------------------------------------
# Civil Execution: planned vs achieved quantities + labour deployed
# --------------------------------------------------------------------------
ACTIVITIES = [
    ("Excavation", "Cum", 0.00, 0.30, 9000),
    ("PCC", "Cum", 0.05, 0.35, 900),
    ("RCC Concrete", "Cum", 0.12, 0.70, 5200),
    ("Reinforcement", "MT", 0.12, 0.70, 620),
    ("Formwork", "Sqm", 0.12, 0.72, 24000),
    ("Blockwork", "Cum", 0.40, 0.85, 2600),
    ("Plaster", "Sqm", 0.55, 0.95, 30000),
]
civil_rows = []
for s in dim_site.itertuples():
    h = HEALTH[s.SiteKey]
    scale = s.ContractValueCr / 300
    for m in active_months(s):
        p = prog.loc[(s.SiteKey, m.date())]
        for act, unit, a0, a1, total in ACTIVITIES:
            pp = p.PlannedProgressPct
            if a0 <= pp <= a1 + 0.05:
                planned = total * scale / ((a1 - a0) * 30) * RNG.uniform(0.85, 1.15) * 2.2
                achieved = planned * clamp(RNG.normal(0.92 * h ** 1.4, 0.07), 0.4, 1.15)
                civil_rows.append(dict(SiteKey=s.SiteKey, MonthStart=m.date(), Activity=act, Unit=unit, PlannedQty=round(planned, 1), AchievedQty=round(achieved, 1)))
fact_civil = pd.DataFrame(civil_rows)

labour_rows = []
for s in dim_site.itertuples():
    h = HEALTH[s.SiteKey]
    for m in active_months(s):
        p = prog.loc[(s.SiteKey, m.date())]
        planned_l = int(s.ContractValueCr * 1.2 * (0.3 + 0.7 * np.sin(np.pi * clamp(p.PlannedProgressPct, 0.02, 0.98))))
        actual_l = int(planned_l * clamp(RNG.normal(0.9 * h, 0.05), 0.5, 1.1))
        labour_rows.append(dict(SiteKey=s.SiteKey, MonthStart=m.date(), PlannedLabour=planned_l, AvgLabourDeployed=actual_l,
                                SkilledPct=round(clamp(RNG.normal(0.42, 0.05), 0.25, 0.6), 3)))
fact_labour = pd.DataFrame(labour_rows)

# --------------------------------------------------------------------------
# EHS & Safety
# --------------------------------------------------------------------------
ehs_rows = []
staff = fact_headcount.groupby(["SiteKey", "MonthStart"]).ActualHeadcount.sum()
for r in fact_labour.itertuples():
    h = HEALTH[r.SiteKey]
    people = r.AvgLabourDeployed + staff.loc[(r.SiteKey, r.MonthStart)]
    manhours = int(people * 26 * 9)
    risk = (manhours / 1e6) * (0.9 + (1 - h) * 6)
    ehs_rows.append(
        dict(
            SiteKey=r.SiteKey,
            MonthStart=r.MonthStart,
            ManHours=manhours,
            LTI=int(RNG.poisson(manhours / 1e6 * (0.25 + (1 - h) * 10))),
            MedicalTreatmentCases=int(RNG.poisson(risk * 2.2)),
            FirstAidCases=int(RNG.poisson(risk * 9 + 1)),
            NearMisses=int(RNG.poisson(risk * 14 + 3)),
            UnsafeActsReported=int(RNG.poisson(people * 0.09)),
            ObservationsClosed=0,
            ToolboxTalks=int(RNG.poisson(22)),
            SafetyInspections=int(RNG.poisson(9 * h)),
            TrainingHours=int(people * RNG.uniform(0.4, 1.1) * h),
        )
    )
fact_ehs = pd.DataFrame(ehs_rows)
fact_ehs["ObservationsClosed"] = (fact_ehs.UnsafeActsReported * [clamp(RNG.normal(0.86 * HEALTH[k] ** 1.5, 0.05), 0.4, 1) for k in fact_ehs.SiteKey]).round().astype(int)

# --------------------------------------------------------------------------
# IT & ERP
# --------------------------------------------------------------------------
TICKET_CATS = ["Hardware", "Network", "ERP", "Email & Collaboration", "Access & Security", "Software"]
CAT_P = [0.22, 0.20, 0.24, 0.12, 0.12, 0.10]
SLA_HRS = {"P1": 4, "P2": 8, "P3": 24, "P4": 72}
tk_rows, itm_rows = [], []
tk = 0
staff_by = fact_headcount.groupby(["SiteKey", "MonthStart"]).ActualHeadcount.sum()
for s in dim_site.itertuples():
    h = HEALTH[s.SiteKey]
    n_months = 0
    for m in active_months(s):
        staff = int(staff_by.loc[(s.SiteKey, m.date())])
        n_months += 1
        # tickets
        for _ in range(int(RNG.poisson(staff * 0.22 + 2))):
            tk += 1
            pr = RNG.choice(["P1", "P2", "P3", "P4"], p=[0.06, 0.22, 0.47, 0.25])
            cat = RNG.choice(TICKET_CATS, p=CAT_P)
            opened = pd.Timestamp(m) + pd.Timedelta(hours=int(RNG.integers(0, 27 * 24)))
            hrs = float(RNG.gamma(2.0, SLA_HRS[pr] * 0.45 / (h ** 2.2)))
            closed = opened + pd.Timedelta(hours=hrs)
            status = "Closed" if closed <= DATA_END else "Open"
            tk_rows.append(dict(TicketID=f"IT{tk:06d}", SiteKey=s.SiteKey, OpenedDate=opened.date(), Category=cat, Priority=pr,
                                ResolutionHours=round(hrs, 1) if status == "Closed" else None,
                                SLAHours=SLA_HRS[pr], SLAMet=bool(status == "Closed" and hrs <= SLA_HRS[pr]), Status=status))
        adoption = clamp(0.55 + 0.38 * min(n_months / 18, 1) * h + RNG.normal(0, 0.02), 0.4, 0.97)
        owned = int(staff * 1.05) + 5
        itm_rows.append(dict(SiteKey=s.SiteKey, MonthStart=m.date(),
                             NetworkUptimePct=round(clamp(RNG.normal(99.7 - (1 - h) * 3.5, 0.15), 95, 99.99), 2),
                             ERPActiveUsers=int(staff * adoption), ERPLicensedUsers=staff,
                             ERPTransactions=int(staff * adoption * RNG.uniform(55, 80)),
                             LicencesOwned=owned, LicencesUsed=int(owned * clamp(RNG.normal(0.86, 0.05), 0.6, 1)),
                             Devices=int(staff * 1.3), PatchCompliancePct=round(clamp(RNG.normal(93 * h, 3), 70, 100), 1),
                             SecurityIncidents=int(RNG.poisson(0.15 + (1 - h) * 0.8)),
                             ITCostLakh=round(staff * RNG.uniform(0.09, 0.13), 2)))
fact_it_tickets = pd.DataFrame(tk_rows)
fact_it_monthly = pd.DataFrame(itm_rows)

# --------------------------------------------------------------------------
# Branding & Marketing
# --------------------------------------------------------------------------
CHANNELS = [("LinkedIn", 1.0, 0.035, 0.0040, 1.8), ("Website / SEO", 1.4, 0.020, 0.0060, 1.2), ("Instagram", 1.8, 0.050, 0.0012, 1.0),
            ("Industry Expo", 0.12, 0.150, 0.0300, 6.0), ("Email Newsletter", 0.25, 0.080, 0.0050, 0.4), ("Print & Hoardings", 0.9, 0.004, 0.0006, 3.5)]
camp_rows = []
for i, m in enumerate(months):
    growth = 1 + i * 0.03
    season = 1 + 0.25 * np.sin((m.month - 1) / 12 * 2 * np.pi)
    for ch, imp_scale, eng_rate, lead_rate, spend in CHANNELS:
        imps = int(120000 * imp_scale * growth * season * RNG.uniform(0.8, 1.2))
        if ch == "Industry Expo" and m.month not in (2, 9, 11):
            imps = 0
        eng = int(imps * eng_rate * RNG.uniform(0.8, 1.2))
        leads = int(RNG.poisson(max(imps * lead_rate / 30, 0.01)))
        camp_rows.append(dict(MonthStart=m.date(), Channel=ch, Impressions=imps, Engagements=eng, Leads=leads,
                              SpendLakh=round(spend * season * RNG.uniform(0.8, 1.2) if imps else 0, 2)))
fact_campaigns = pd.DataFrame(camp_rows)

SECTORS = ["Industrial", "Commercial", "Infrastructure", "Residential", "Institutional", "Power"]
REGIONS = ["West", "Central", "South", "North"]
SRC = ["LinkedIn", "Website / SEO", "Industry Expo", "Referral", "Repeat Client", "Email Newsletter"]
enq_rows = []
eq = 0
for m in months:
    for _ in range(int(RNG.poisson(9))):
        eq += 1
        src = RNG.choice(SRC, p=[0.18, 0.2, 0.14, 0.18, 0.22, 0.08])
        d = pd.Timestamp(m) + pd.Timedelta(days=int(RNG.integers(0, 27)))
        value = round(float(RNG.lognormal(4.6, 0.7)), 1)
        age = (DATA_END - d).days
        p_bid = 0.62 if src in ("Repeat Client", "Referral") else 0.45
        if age < 30:
            stage = "Enquiry"
        elif RNG.random() > p_bid:
            stage = "Not Pursued"
        elif age < 120:
            stage = "Bid Submitted"
        else:
            win_p = 0.42 if src in ("Repeat Client", "Referral") else 0.24
            stage = "Won" if RNG.random() < win_p else "Lost"
        enq_rows.append(dict(EnquiryID=f"EQ{eq:05d}", EnquiryDate=d.date(), Source=src, Sector=RNG.choice(SECTORS),
                             Region=RNG.choice(REGIONS, p=[0.45, 0.2, 0.2, 0.15]), EstValueCr=value, Stage=stage))
fact_enquiries = pd.DataFrame(enq_rows)

# --------------------------------------------------------------------------
# Write
# --------------------------------------------------------------------------
TABLES = {
    "DimDate": dim_date,
    "DimSite": dim_site,
    "DimDepartment": dim_dept,
    "DimVendor": dim_vendor,
    "FactProgress": fact_progress,
    "FactMilestones": fact_milestones,
    "FactFinance": fact_finance,
    "FactBilling": fact_billing,
    "FactHeadcount": fact_headcount,
    "FactRecruitment": fact_recruitment,
    "FactAttrition": fact_attrition,
    "FactPurchaseOrders": fact_po,
    "FactStock": fact_stock,
    "FactCivilQuantities": fact_civil,
    "FactLabour": fact_labour,
    "FactEHS": fact_ehs,
    "FactITTickets": fact_it_tickets,
    "FactITMonthly": fact_it_monthly,
    "FactCampaigns": fact_campaigns,
    "FactEnquiries": fact_enquiries,
}
for name, df in TABLES.items():
    df.to_csv(os.path.join(OUT, f"{name}.csv"), index=False, date_format="%Y-%m-%d")
    print(f"{name:22s} {len(df):>7,d} rows  {len(df.columns)} cols")
