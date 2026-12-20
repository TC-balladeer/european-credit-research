from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from credit import load,snapshot,project

ROOT=Path(__file__).parent
def write(name,rows):
    with open(ROOT/"results"/name,"w",newline="",encoding="utf8") as file:
        writer=csv.DictWriter(file,fieldnames=rows[0].keys()); writer.writeheader(); writer.writerows(rows)

def main():
    data=load(ROOT/"data"/"credit_inputs.csv"); scenarios=load(ROOT/"data"/"scenarios.csv")
    observed=[snapshot(x) for x in data]; rows=[r for x in data for r in project(x,scenarios)]
    write("reported_credit_metrics.csv",observed); write("scenario_results.csv",rows)
    plt.style.use("seaborn-v0_8-whitegrid")
    fig,ax=plt.subplots(2,2,figsize=(11,8),layout="constrained")
    fig.get_layout_engine().set(rect=(.015,.05,.97,.94))
    names=[r["issuer"] for r in observed]; colors=["#174a7e","#df6c26"]
    ax[0,0].bar(names,[r["gross_leverage"] for r in observed],color=colors)
    ax[0,0].set_title("FY26 actual: gross debt / EBITDA",loc="left",weight="bold"); ax[0,0].set_ylabel("x")
    ax[0,1].bar(names,[r["cash_to_year1_service"] for r in observed],color=colors)
    ax[0,1].set_title("FY26 actual: cash / next-year debt service",loc="left",weight="bold"); ax[0,1].set_ylabel("x")
    for j,d in zip(ax[1],data):
        for name,c in [("Base","#2a9d8f"),("Adverse","#e9a23b"),("Severe","#b64242")]:
            rs=[r for r in rows if r["issuer"]==d["issuer"] and r["scenario"]==name]
            j.plot([0]+[r["year"] for r in rs],[d["gross_cash"]*.9/1000]+[r["closing_cash_proxy"]/1000 for r in rs],"-o",label=name,color=c)
        j.axhline(0,color="black",linewidth=.7)
        j.set_title(d["issuer"]+": illustrative cash path",loc="left",weight="bold")
        j.set_xlabel("Years after FY26"); j.set_ylabel(d["currency"]+" bn")
        j.set_xticks(range(6)); j.legend(frameon=False,loc="best")
    fig.suptitle("European airline credit research | reported inputs and conditional stress scenarios",fontsize=14,weight="bold")
    fig.text(.028,.012,"Source: FY26 annual reports / 20-F. Bottom panels show assumptions, not predictions. No refinancing or new financing in model.",fontsize=8)
    for ext in ("svg","png"): fig.savefig(ROOT/"results"/f"credit_stress.{ext}",dpi=170,bbox_inches="tight")
    for s in observed: print(s)
    for r in rows:
        if r["year"] in (1,5): print(r["issuer"],r["scenario"],r["year"],round(r["dscr"],2),round(r["closing_cash_proxy"],1),round(r["funding_gap"],1))

if __name__=="__main__": main()
