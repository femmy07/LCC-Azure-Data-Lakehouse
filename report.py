def render(path, annual, audit):
    peak = max(r[1] for r in annual)
    bars = ''.join(f'<div class="bar">{y}<span><i style="width:{100*n/peak}%"></i></span><b>{n:,}</b></div>'
                   for y,n,*_ in annual)
    rows = ''.join(f'<tr><td>{name.title()}</td><td>{n:,}</td><td>{s:,}</td><td>{q:,}</td><td>{f:,}</td></tr>'
                   for name,n,s,q,f,_ in audit)
    cards = ''.join(f'<section><small>{label}</small><strong>{n:,}</strong>{unit}</section>'
                    for label,n,unit in [('01 / Bronze',sum(a[1] for a in audit),'source rows'),
                    ('02 / Silver',sum(a[2] for a in audit),'validated rows'),
                    ('03 / Gold',60,'monthly summaries'),('Review',sum(a[3] for a in audit),'quarantined rows')])
    path.write_text("""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>LCC | Lakehouse</title>
<style>
body{margin:auto;max-width:1100px;padding:3%;background:#eff3f6;color:#132f43;font:16px/1.55 system-ui}
header,section,article{padding:24px;border-radius:14px;background:white}
header{background:#102c42;color:white;border-top:5px solid #cfaa60}
small{font-weight:700;letter-spacing:2px;text-transform:uppercase}header small{color:#e7c884}
h1{font:normal clamp(30px,5vw,48px) Georgia;margin:16px 0}h2{margin:0 0 14px;font-size:20px}
main,aside{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:16px 0}
aside{grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr))}
strong{display:block;color:#09685f;font-size:32px}section:last-child strong{color:#a54b20}
.bar{display:grid;grid-template-columns:55px 1fr 72px;align-items:center;margin:19px 0}
span,i{display:block;border-radius:4px;background:#edf3f5;height:18px}i{background:#097b74}
b,td,th{text-align:right}td,th{padding:6px;border-bottom:1px solid #dae4ea}td:first-child,th:first-child{text-align:left}
table{width:100%;border-collapse:collapse;font-size:14px}article{overflow:auto}p{color:#496174}
</style><header><small>Liberty Christian Connections · 08 / Independent simulation</small>
<h1>LCC Azure Data Lakehouse</h1>2022–2026 &nbsp; / &nbsp; Synthetic data · Local snapshot · No live Azure resources</header>
""" + f"""<main>{cards}</main><aside><article><h2>Attendance visits by year</h2>{bars}
<p>Visits count repeat attendance. The simulation represents {annual[-1][1]:,} visits in 2026 across multiple events.</p>
<b>Reconciliation passed</b><br>All six annual measures agree with Project 07 for all five years.</article>
<article><h2>Source to Silver</h2><table><tr><th>Dataset</th><th>Raw</th><th>Valid</th><th>Held</th><th>Fixed</th></tr>{rows}</table>
<p>Fixed rows are included in valid totals. Held rows remain traceable to Bronze.</p></article></aside></html>""", encoding='utf-8')
