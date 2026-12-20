"""Scenario-based financial credit analysis with reported debt schedules."""
import csv
from math import isfinite

def load(path):
    with open(path,newline="",encoding="utf-8-sig") as file:
        return [{k:v if k in ("issuer","currency","scenario") else int(v) if k=="year" else float(v)
                for k,v in row.items()} for row in csv.DictReader(file)]

def snapshot(r):
    ebitda=r["ebit"]+r["da"]
    return dict(issuer=r["issuer"],currency=r["currency"],ebitda=ebitda,
        ebitda_margin=ebitda/r["revenue"],gross_leverage=r["gross_debt"]/ebitda,
        net_cash=r["gross_cash"]-r["gross_debt"],
        ebit_finance_coverage=r["ebit"]/r["finance_expense"],
        cash_to_year1_service=r["gross_cash"]/r["ds_y1"],
        contractual_service_total=sum(r[f"ds_y{i}"] for i in range(1,6))+r["ds_beyond"])

def project(r,scenarios,variable_share=.6,conversion_tax=None,haircut=.1,capex_inflation=.02,wc_fraction=.03):
    if not 0<=variable_share<=1 or not 0<=haircut<1 or capex_inflation<0 or wc_fraction<0:
        raise ValueError("Invalid scenario assumption")
    if any(not isfinite(v) for k,v in r.items() if k not in ("issuer","currency")):
        raise ValueError("Nonfinite input")
    if r["revenue"]<=0 or r["gross_debt"]<0 or r["gross_cash"]<0 or r["finance_expense"]<=0:
        raise ValueError("Invalid balance")
    if any(r[f"ds_y{i}"]<0 for i in range(1,6)) or r["ds_beyond"]<0:
        raise ValueError("Debt service cannot be negative")
    tax=conversion_tax if conversion_tax is not None else (.10 if r["currency"]=="EUR" else .25)
    if not 0<=tax<=1: raise ValueError("Invalid tax assumption")
    names=sorted({s["scenario"] for s in scenarios})
    rows=[]
    for name in names:
        sequence=sorted([s for s in scenarios if s["scenario"]==name],key=lambda s:s["year"])
        if [s["year"] for s in sequence]!=[1,2,3,4,5]:
            raise ValueError("Scenario must define five unique years")
        revenue,fuel,da,capex=r["revenue"],r["fuel"],r["da"],r["capex"]
        other=revenue-fuel-(r["ebit"]+da)
        cash=r["gross_cash"]*(1-haircut)
        for s in sequence:
            g,fp,oi=s["revenue_growth"],s["fuel_price_change"],s["other_cost_inflation"]
            if min(g,fp,oi)<=-1 or not all(isfinite(x) for x in (g,fp,oi)):
                raise ValueError("Invalid shock")
            prior=revenue; revenue*=1+g
            fuel*= (1+g)*(1+fp)
            other*= (1+variable_share*g)*(1+oi)
            da*=1+capex_inflation; capex*=1+capex_inflation
            ebitda=revenue-fuel-other; ebit=ebitda-da
            cash_tax=max(ebit,0)*tax
            wc=wc_fraction*(revenue-prior)
            cfads=ebitda-cash_tax-capex-wc
            y=s["year"]; service=r[f"ds_y{y}"]
            after=cfads-service; cash+=after
            rows.append(dict(issuer=r["issuer"],currency=r["currency"],scenario=name,year=y,
                revenue=revenue,ebitda=ebitda,ebit=ebit,ebitda_margin=ebitda/revenue,
                fuel=fuel,capex=capex,cash_tax=cash_tax,working_capital=wc,cfads=cfads,
                contractual_service=service,dscr=cfads/service if service>0 else None,
                post_service_cashflow=after,closing_cash_proxy=cash,funding_gap=max(-cash,0)))
    return rows
