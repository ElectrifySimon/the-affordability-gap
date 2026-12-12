#!/usr/bin/env python3
"""Build the affordability story from the house shell and the ledger."""
import csv
import html
import re
from pathlib import Path

W = Path(__file__).parent
SHELL = Path.home() / ".hermes/skills/productivity/datastory/templates/story/shell.html"

LEDGER = {}
for r in csv.DictReader((W / "data/ledger.csv").open()):
    LEDGER[r["figure"]] = r


def v(slug):
    return float(LEDGER[slug]["value"])


def fmt(x, dp=2):
    s = f"{x:,.{dp}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def src(*slugs):
    seen, out = set(), []
    for s in slugs:
        r = LEDGER[s]
        key = (r["publisher"], r["date"][:4])
        if key in seen:
            continue
        seen.add(key)
        out.append(f'{r["publisher"]} ({r["date"][:4]})')
    return "; ".join(out) + "."


# ---------- shell ----------
shell = SHELL.read_text()
CSS = re.search(r"<style>(.*?)</style>", shell, re.S).group(1)
HEADER = re.search(r'(<header class="site-header">.*?</header>)', shell, re.S).group(1)
FOOTER = re.search(r'(<footer class="site-foot">.*?</footer>)', shell, re.S).group(1)

EXTRA_CSS = """
.act .lead{font-size:18px;line-height:1.55;margin:0 0 20px;max-width:680px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:24px;margin:8px 0 28px}
.stat .num{margin:0 0 6px;font:700 30px/1 var(--font-display);letter-spacing:-.02em;color:var(--accent)}
.stat .cap{margin:0;font-size:14px;line-height:1.45;color:var(--muted);max-width:28ch}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:18px;margin:26px 0 34px}
.kpi{border:1px solid var(--line);border-radius:6px;padding:18px 18px 16px}
.kpi .lab{margin:0 0 8px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted)}
.kpi .val{margin:0 0 6px;font:700 30px/1 var(--font-display);letter-spacing:-.02em;color:var(--accent)}
.kpi .sub{margin:0;font-size:13px;line-height:1.45;color:var(--muted)}
.tablewrap{border:1px solid var(--line);border-radius:6px;overflow-x:auto;margin:26px 0 18px}
table{border-collapse:collapse;width:100%;font-size:14px}
th,td{text-align:left;padding:11px 14px;border-bottom:1px solid var(--line);white-space:nowrap}
th{font:600 12px/1 var(--font-display);letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
tbody tr:last-child td{border-bottom:0}
.count{margin:0 0 26px;font-size:13px;color:var(--muted)}
svg text{font-family:var(--font-ui)}
svg .ax{fill:var(--muted);font-size:13px}
svg .axn{fill:var(--muted);font-size:13px;text-anchor:middle}
svg .cat{fill:var(--ink);font-size:14px;text-anchor:middle}
svg .vl{fill:var(--ink);font-size:15px;font-weight:600}
svg .vlm{fill:var(--ink);font-size:15px;font-weight:600;text-anchor:middle}
svg .note{fill:var(--muted);font-size:13px}
@media(max-width:760px){
  .stats,.kpis{grid-template-columns:1fr}
  svg .ax,svg .axn,svg .note{font-size:26px}
  svg .vl,svg .vlm,svg .cat{font-size:27px}
  .card{padding:18px 16px 16px}
}
"""


def page(name, title, eyebrow, h1, standfirst, body, active):
    depth = "" if "/" not in name else "../"
    hd = HEADER
    for href, key in (("index.html", "home"), ("insights/", "insights"),
                      ("dashboard/", "dash"), ("references/", "refs")):
        hd = hd.replace(f'href="{href}"', f'href="{depth}{href}"')

    def pick(m):
        tag = m.group(0)
        want = {"home": f'href="{depth}index.html"', "insights": f'href="{depth}insights/"',
                "dash": f'href="{depth}dashboard/"', "refs": f'href="{depth}references/"'}[active]
        if 'aria-label="What happened"' in tag and "href=" not in tag:
            tag = tag.replace("<a ", f'<a href="{depth}index.html" ', 1)
        is_on = want in tag
        tag = re.sub(r'class="ibtn[^"]*"', 'class="ibtn on"' if is_on else 'class="ibtn"', tag)
        tag = re.sub(r'\s*aria-current="page"', '', tag)
        return tag

    hd = re.sub(r'<a class="ibtn[^"]*"[^>]*>', pick, hd)
    ft = FOOTER.replace('href="references/"', f'href="{depth}references/"')
    for tok, val in (("{{DOMAIN}}", "Electricity prices"), ("{{EVENT}}", "2026"),
                     ("{{PUBLISHER}}", "ElectrifySimon"), ("{{BUILD_MONTH}}", "December 2026")):
        hd = hd.replace(tok, val)
        ft = ft.replace(tok, val)
    return f"""<!doctype html>
<html lang="en" data-theme="light" data-shell="story/v2">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="Electricity affordability, 2026. What a tariff discount does to the household that cannot pay.">
<link rel="icon" href="{depth}assets/favicon.ico" sizes="any">
<link rel="icon" type="image/svg+xml" href="{depth}assets/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="{depth}assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="{depth}assets/favicon-16.png">
<link rel="apple-touch-icon" sizes="180x180" href="{depth}assets/apple-touch-icon.png">
<meta name="theme-color" content="#0B2233">
<style>{CSS}{EXTRA_CSS}</style>
</head>
<body>
{hd}
<section class="hero"><div class="hero-mark" aria-hidden="true"><svg viewBox="0 0 100 100"><rect x="11" y="52" width="18" height="36" rx="5" fill="#FFB020"/><rect x="41" y="30" width="18" height="58" rx="5" fill="#FFB020"/><rect x="71" y="8" width="18" height="80" rx="5" fill="#FFB020"/></svg></div>
  <div class="wrap">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <p class="standfirst">{standfirst}</p>
  </div>
</section>
<main class="wrap">
{body}
</main>
{ft}
<script>
(function(){{var b=document.querySelector('[data-toggle-theme]');if(!b)return;
b.addEventListener('click',function(){{var h=document.documentElement;
h.setAttribute('data-theme',h.getAttribute('data-theme')==='dark'?'light':'dark');}});}})();
(function(){{var t=document.getElementById('ledger');if(!t)return;
var body=t.tBodies[0],rows=[].slice.call(body.rows),count=document.getElementById('count');
function paint(){{var n=body.rows.length;if(count)count.textContent=n+' countries';}}
[].forEach.call(t.querySelectorAll('th[data-sort]'),function(th){{
 var dir=1;th.style.cursor='pointer';
 th.addEventListener('click',function(){{
  var i=[].indexOf.call(th.parentNode.children,th);
  rows.sort(function(a,b){{var x=a.cells[i].dataset.v||a.cells[i].textContent,y=b.cells[i].dataset.v||b.cells[i].textContent;
   var nx=parseFloat(x),ny=parseFloat(y);
   return (isNaN(nx)||isNaN(ny)?x.localeCompare(y):nx-ny)*dir;}});
  dir=-dir;rows.forEach(function(r){{body.appendChild(r);}});paint();}});}});
paint();}})();
</script>
</body>
</html>
"""


# ---------- charts ----------
ACC = "#0073AB"
INK = "#16232c"
MUT = "#58585A"
LINE = "#dbe3e8"
W_, H_ = 720, 340
L, R, T, B = 112, 692, 34, 286


def card(title, unit, svg, source):
    return (f'<figure class="card"><h3>{title}</h3><p class="unit">{unit}</p>'
            f'<div class="plot chart">{svg}</div><p class="src">Source: {source}</p></figure>')


def bars_v(cats, vals, labels, accent_i=0, ymax=None, dp=0, suffix=""):
    ymax = ymax or max(vals) * 1.18
    n = len(cats)
    step = (R - L) / n
    bw = min(96, step * 0.52)
    out = [f'<svg viewBox="0 0 {W_} {H_}" role="img" preserveAspectRatio="xMidYMid meet">']
    for g in range(5):
        y = B - (B - T) * g / 4
        out.append(f'<line x1="{L}" y1="{y:.1f}" x2="{R}" y2="{y:.1f}" stroke="{LINE}" stroke-width="1"/>')
        out.append(f'<text class="ax" x="{L-10}" y="{y+4:.1f}" text-anchor="end">{fmt(ymax*g/4,dp)}</text>')
    for i, (c, val) in enumerate(zip(cats, vals)):
        cx = L + step * (i + 0.5)
        h = (B - T) * val / ymax
        fill = ACC if i == accent_i else "#c9d6dd"
        out.append(f'<rect x="{cx-bw/2:.1f}" y="{B-h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{fill}" rx="3"/>')
        out.append(f'<text class="vlm" x="{cx:.1f}" y="{B-h-10:.1f}">{labels[i]}{suffix}</text>')
        out.append(f'<text class="cat" x="{cx:.1f}" y="{B+26}">{c}</text>')
    out.append('</svg>')
    return "".join(out)


def bars_h(cats, vals, labels, accent_i=0, suffix=""):
    xmax = max(vals) * 1.3
    n = len(cats)
    step = (B - T) / n
    bh = min(46, step * 0.5)
    out = [f'<svg viewBox="0 0 {W_} {H_}" role="img" preserveAspectRatio="xMidYMid meet">']
    out.append(f'<line x1="{L}" y1="{T}" x2="{L}" y2="{B}" stroke="{LINE}" stroke-width="1"/>')
    for i, (c, val) in enumerate(zip(cats, vals)):
        cy = T + step * (i + 0.5)
        w = (R - L - 60) * val / xmax
        fill = ACC if i == accent_i else "#c9d6dd"
        out.append(f'<rect x="{L}" y="{cy-bh/2:.1f}" width="{w:.1f}" height="{bh:.1f}" fill="{fill}" rx="3"/>')
        out.append(f'<text class="vl" x="{L+w+12:.1f}" y="{cy+5:.1f}">{labels[i]}{suffix}</text>')
        out.append(f'<text class="cat" x="{L+8}" y="{cy-bh/2-8:.1f}" text-anchor="start">{c}</text>')
    out.append('</svg>')
    return "".join(out)


# ---------- pages ----------
acts = [
    ("Egypt's poorest household pays 25% of supply and the state pays 104.2 billion pounds",
     ["The Egyptian household that consumes 50 kWh a month pays a quarter of what its supply costs. "
      "The rest comes from a budget line of EGP 104.2 billion for FY2026/27, 39% above the year before. "
      "Affordability is bought every month, at the meter, one band at a time.",
      "The purchase is not aimed at a household. It is applied inside a band, per kilowatt-hour. "
      "Up to the band ceiling the discount repeats on every unit consumed, and the tariff schedule is "
      "published, so the size of the transfer can be read off the same page as the price."],
     card("At 50 kWh an Egyptian household pays a quarter of supply cost",
          "Share of cost of supply paid by household (%), Egypt, 2026.",
          bars_v(["50 kWh", "200 kWh", "500 kWh", "2,000 kWh"],
                 [v("egypt_share_50"), v("egypt_share_200"), v("egypt_share_500"), v("egypt_share_2000")],
                 [fmt(v("egypt_share_50"), 0), fmt(v("egypt_share_200"), 0),
                  fmt(v("egypt_share_500"), 0), fmt(v("egypt_share_2000"), 0)],
                 accent_i=0, ymax=110, suffix="%"),
          src("egypt_share_50"))),
    ("The discount is per kilowatt-hour, so a 500 kWh household collects 5.5 times the poorest subsidy",
     ["Multiply the consumption in each band by the share the state covers and the monthly "
      "transfer becomes a number. At 50 kWh it is 37.5 "
      "kilowatt-hours' worth of subsidy a month. At 500 kWh it is 205, five and a half times as much, "
      "for a household with ten times the consumption.",
      "That arithmetic is the whole distribution. A lifeline tariff is progressive on the rate and "
      "regressive on the amount, because the amount is proportional to use. The household best able to "
      "pay receives the largest subsidy, and no targeting list, registry or social worker is involved."],
     card("A 500 kWh household collects 5.5 times the subsidy of the poorest",
          "Subsidy per household (kWh-equivalent a month), Egypt, 2026.",
          bars_v(["50 kWh", "500 kWh"], [v("egypt_subsidy_50"), v("egypt_subsidy_500")],
                 [fmt(v("egypt_subsidy_50"), 1), fmt(v("egypt_subsidy_500"), 0)],
                 accent_i=1, ymax=240),
          src("egypt_share_50", "egypt_subsidy_500"))),
    ("Nigeria booked 1.928 trillion naira and lost 37% of its power",
     ["Nigeria runs the same design with one difference: the state records the gap as an obligation and "
      "then leaves it unpaid. The 2025 obligation was NGN 1.928 trillion, against an allowed tariff of "
      "0.08 dollars a kWh and an African average of 0.19.",
      "The utility recovers less than its full cost, so it cannot fund the network it bills against. "
      "Losses ran at 37.03% "
      "against 20.54% allowed, and collection at 77.6%. A household that receives a discount it never "
      "sees in cash pays the difference in outages, in diesel, and in the power that disappears before "
      "it is billed."],
     card("Nigeria's allowed tariff is 42% of its African peers",
          "Allowed end-user tariff (USD per kWh), 2025.",
          bars_v(["Nigeria", "African peers"], [v("nigeria_tariff_2025"), v("nigeria_peer_avg")],
                 ["0.08", "0.19"], accent_i=0, ymax=0.24, dp=2),
          src("nigeria_tariff_2025"))),
    ("Pakistan's poorest band now carries 37% debt surcharge, 11.72 to 22.44 rupees since 2018",
     ["The unpaid gap does not disappear. It becomes debt, and the debt becomes a line in the tariff. "
      "Pakistan's circular debt passed PKR 2.6 trillion in FY2025, and the effective tariff moved from "
      "12.5 to 34.45 rupees a kWh in ten years.",
      "At 22.44 rupees the bottom quintile pays nearly double its 2018 bill, and 37% of that is the "
      "circular-debt surcharge. The freeze produced the increase it was meant to prevent, and it "
      "delivered the increase to the household it was meant to protect."],
     card("Pakistan's poorest band carries a 37% debt surcharge",
          "Bottom quintile tariff (PKR per kWh), 2018 and 2025.",
          bars_v(["2018", "2025"], [v("pakistan_poor_2018"), v("pakistan_poor_2025")],
                 ["11.72", "22.44"], accent_i=1, ymax=26, dp=1),
          src("pakistan_poor_2025"))),
    ("India pays 21.32% of revenue in cash and the gap fell to 0.07 rupees",
     ["India separates the two questions. Its tariff is set against the cost of supply, and the "
      "affordability gap is paid to the utility as a billed subsidy: INR 2,40,992 crore, 21.32% of "
      "revenue, in FY2024-25.",
      "Solvency follows the transfer, not the suppression of the gap. The cash-adjusted gap fell from 0.32 to 0.07 rupees a kWh, and discoms posted a profit "
      "after tax of INR 2,701 crore after two years of losses.",
      "The decision follows: publish the cost of supply for each band, convert the implicit discount "
      "into a named transfer, and pay it on time. A government can protect the household and still send "
      "the right price signal, but only if the protection is a line in the budget rather than a hole in "
      "the tariff."],
     card("Cash paid against the bill closed a 0.32 rupee hole",
          "Cash-adjusted ACS-ARR gap (INR per kWh), FY24 and FY25.",
          bars_v(["FY2023-24", "FY2024-25"], [v("india_gap_fy24"), v("india_gap_fy25")],
                 ["0.32", "0.07"], accent_i=1, ymax=0.4, dp=2),
          src("india_gap_fy25"))),
]

root_body = "\n".join(
    f'<section class="act"><h2>{h}</h2>' + "".join(f'<p>{p}</p>' for p in paras) + fig + "</section>"
    for h, paras, fig in acts[:-1])
res = acts[-1]
root_body += (f'<section class="act"><h2>{res[0]}</h2>' + "".join(f"<p>{p}</p>" for p in res[1]) +
              f'<div class="stats">'
              f'<div class="stat"><div class="num">21.32%</div><div class="cap">of utility revenue paid as billed subsidy, India, FY2024-25</div></div>'
              f'<div class="stat"><div class="num">0.07</div><div class="cap">rupees a kWh, the cash-adjusted gap, from 0.32</div></div>'
              f'<div class="stat"><div class="num">2,701</div><div class="cap">crore rupees of profit after tax, from a loss the year before</div></div>'
              f'</div>' + res[2] + "</section>")

GOV = "A 500 kWh household collects the largest subsidy in Egypt"
root = page("index.html", GOV + " · Affordability 2026", "What the discount does",
            GOV,
            "Egypt pays 104.2 billion pounds to hold the household share at a quarter of cost. The "
            "transfer rises with consumption, and where the state does not pay it, the household "
            "pays it later.",
            root_body, "home")

# insights
def gap_chart():
    cats = ["50 kWh", "200 kWh", "500 kWh", "2,000 kWh"]
    vals = [100 - v("egypt_share_50"), 100 - v("egypt_share_200"),
            100 - v("egypt_share_500"), 100 - v("egypt_share_2000")]
    return card("Treasury pays 75 cents of every dollar at the 50 kWh band",
                "Share of cost of supply covered by the budget (%), Egypt, 2026.",
                bars_h(cats, vals, [fmt(x, 0) for x in vals], accent_i=0, suffix="%"),
                src("egypt_share_50", "egypt_share_2000"))


ins_body = """
<section class="act"><h2>Publishing the cost of supply puts 75% of the 50 kWh bill on the budget</h2>
<p>The schedule already exists inside the regulator and the ministry. Publishing it as a cost per kWh
for each band turns the tariff into a statement that can be audited, and the subsidy into a number a
parliament votes on rather than a residual that appears after the fact.</p>
<p>Egypt is the model, not because the transfer is designed well but because the taper is public: the
household pays 25% at 50 kWh, 42% at 200, 59% at 500 and the full cost at 2,000. The share the
treasury covers is the same schedule read from the other side, which is why the incidence can be
computed by anyone holding the tariff sheet.</p>
""" + gap_chart() + """</section>
<section class="act"><h2>A named transfer of 21.32% of revenue reaches the household at 0.07 rupees</h2>
<p>A discount is invisible to the household and uncapped in the aggregate. A transfer against the
billed subsidy is visible, budgeted and payable. India pays 21.32% of utility revenue this way and the
utility stays solvent because the money arrives rather than because the gap was suppressed.</p>
<p>The mechanism needs no targeting registry: the transfer is paid to the utility against the
difference between the cost of supply and the tariff for the named bands, and the household keeps a
price signal at the margin.</p>
<div class="stats">
<div class="stat"><div class="num">21.32%</div><div class="cap">of utility revenue paid as billed subsidy, India, FY2024-25</div></div>
<div class="stat"><div class="num">0.07</div><div class="cap">rupees a kWh, the cash-adjusted gap, from 0.32</div></div>
<div class="stat"><div class="num">2,701</div><div class="cap">crore rupees of profit after tax, from a loss the year before</div></div>
</div></section>
<section class="act"><h2>Paying late turns a 1.928 trillion naira gap into a 37% surcharge</h2>
<p>Three countries carry the same obligation in three different places. Nigeria books the discount and does
not pay it, so the utility runs losses of 37.03% against 20.54% allowed and collects 77.6% of what it
bills. Pakistan defers the gap into the tariff, where the bottom quintile now carries a 37% surcharge
on 22.44 rupees a kWh. India pays it in cash and closes the gap to 0.07.</p>
<div class="tablewrap"><table><thead><tr><th>Instrument</th><th>Size</th><th>Where it lands</th></tr></thead><tbody>
<tr><td>Unpaid, Nigeria</td><td>NGN 1.928 trillion</td><td>Losses at 37.03%, collection at 77.6%</td></tr>
<tr><td>Deferred, Pakistan</td><td>37% of the bottom-quintile bill</td><td>22.44 PKR a kWh, up from 11.72 in 2018</td></tr>
<tr><td>Paid, India</td><td>21.32% of utility revenue</td><td>Gap at 0.07 INR a kWh and a sector profit</td></tr>
</tbody></table></div>
<p>The household pays either way. The only choice is whether it pays through a budget line it can see
or through a surcharge it cannot, and the table above is what each of the three choices costs.</p></section>
"""
ins = page("insights/index.html", "Price the tariff at cost and pay 21.32% of revenue · 2026",
           "What fixes it", "Price the tariff at cost and pay 21.32% of revenue",
           "Three moves, each with a number attached: publish the cost of supply, convert the discount "
           "into a billed transfer, and pay it on time. India does all three at 21.32% of revenue.",
           ins_body, "insights")

# dashboard
kpis = [
    ("25%", "Household share of cost at 50 kWh, Egypt", "The other 75% is a budget line of EGP 104.2 billion"),
    ("37.03%", "Nigeria's ATC&amp;C losses, 2025", "Against 20.54% allowed by the regulator"),
    ("0.07", "India's cash-adjusted gap, rupees a kWh", "Down from 0.32, with subsidy paid at 21.32% of revenue"),
    ("12% vs 3.8%", "Cost of capital, Africa against Europe", "The spread that the tariff has to carry"),
]
dash_body = ("<section class=\"act\"><h2>4 numbers the 2026 tariff has to carry</h2>"
    "<p>The four figures below are the ones a regulator can move and a household cannot. Egypt holds "
    "the household share at a quarter of cost and pays the difference from the budget. Nigeria sets a "
    "tariff at 42% of its peers and loses more than a third of the power before it is billed. India "
    "pays the gap in cash and the gap shrinks. The last number is not a lever inside any one country: "
    "the cost of capital in Africa runs three times the European rate, and the tariff carries it "
    "whether or not the regulator names it.</p>" +
    '<div class="kpis">' + "".join(
        f'<div class="kpi"><div class="lab">{l}</div><div class="val">{n}</div><div class="sub">{s}</div></div>'
        for n, l, s in [(k[0], k[1], k[2]) for k in kpis]) + "</div>" + \
    card("Africa pays 0.141 dollars a kWh against 0.260 in Europe",
         "Household electricity price (USD per kWh), Q3 2026.",
         bars_v(["Africa", "Asia", "Europe", "World"],
                [v("gpp_africa_res_q3_2026"), v("gpp_asia_res_q3_2026"),
                 v("gpp_europe_res_q3_2026"), v("gpp_world_res_q3_2026")],
                ["0.141", "0.088", "0.260", "0.179"], accent_i=0, ymax=0.32, dp=3),
         src("gpp_world_res_q3_2026")) + "</section>")

rows = [
    ("Egypt", "25% at 50 kWh", "104.2", "not published", "not published", "egypt_share_50"),
    ("Nigeria", "0.08", "1,928", "37.03", "77.6", "nigeria_tariff_2025"),
    ("Pakistan", "34.45", "2,600+", "not published", "not published", "pakistan_tariff_2025"),
    ("India", "0.07 gap", "21.32% of revenue", "15.04", "97.00", "india_gap_fy25"),
]
dash_body += ('<section class="act"><h2>4 countries, one published figure per cell</h2>'
              '<p>Each row is a different way of measuring the same obligation. Egypt publishes the '
              'share of cost the household pays, Nigeria the allowed tariff in dollars, Pakistan the '
              'delivered tariff in rupees, India the gap between what the utility recovers and what it '
              'costs to serve. Read side by side, a low price is not the same fact as a small gap, and '
              'only one of the four can say what its subsidy costs.</p>'
              '<div class="tablewrap"><table id="ledger"><thead><tr>'
              '<th data-sort>Country</th><th data-sort>Household price</th><th data-sort>Subsidy</th>'
              '<th data-sort>Losses %</th><th data-sort>Collection %</th></tr></thead><tbody>' +
              "".join(f'<tr><td>{c}</td><td data-v="{p}">{p}</td><td>{s}</td><td data-v="{l}">{l}</td>'
                      f'<td data-v="{k}">{k}</td></tr>' for c, p, s, l, k, _ in rows) +
              '</tbody></table></div><p class="count" id="count">4 countries</p>'
              '<p>Egypt quotes the household share of cost; Nigeria dollars a kWh; Pakistan rupees; India '
              'the gap to cost of supply. A cell marked not published means the regulator has not issued '
              'the figure, and it is left empty rather than estimated.</p></section>')

dash = page("dashboard/index.html", "The affordability ledger · 2026", "The numbers",
            "Four countries, four different ways of paying the gap",
            "One row per country, one source per cell. Where a regulator published nothing, the cell "
            "says so.",
            dash_body, "dash")

# references
docs = {}
for r in LEDGER.values():
    docs.setdefault((r["publisher"], r["document"], r["date"], r["url"]), 0)
    docs[(r["publisher"], r["document"], r["date"], r["url"])] += 1
NDOCS = len({(r["publisher"], r["document"]) for r in LEDGER.values()})
ref_body = ('<section class="act"><h2>' + str(len(LEDGER)) + ' figures from ' + str(NDOCS) +
            ' documents</h2><p>Every number on the four pages maps to a row in the ledger, and every '
            'row names the publisher, the document, the date and the figure it carries. Quoted rows are '
            'read in the document; computed rows state the arithmetic that produced them.</p>'
            '<div class="tablewrap"><table><thead><tr><th>Publisher</th><th>Document</th>'
            '<th>Date</th><th>Figures</th></tr></thead><tbody>' +
            "".join(f'<tr><td><a href="{u}">{p}</a></td><td>{d}</td><td>{dt}</td><td>{n}</td></tr>'
                    for (p, d, dt, u), n in sorted(docs.items())) +
            '<p>The ledger is the only source a page may draw from. Each row is one figure, with the '
            'publisher, the document, the edition date, the URL and whether the value was read in the '
            'document or computed from other rows. A computed row carries its formula in the note '
            'column, so the arithmetic can be repeated rather than trusted. Where a regulator has not '
            'issued a figure the cell stays empty and the page says so, because an estimate presented '
            'as a published number is the one error that cannot be corrected later.</p>'
            '</tbody></table></div><p class="count">' + str(len(LEDGER)) + ' figures, ' +
            str(len(docs)) + ' documents</p><p>Two rows are computed rather than quoted: the subsidy per '
            'household is consumption multiplied by one minus the published share, and the ratio between '
            'the 50 kWh and 500 kWh households is the quotient of the two. Both are shown in the ledger '
            'note so the arithmetic can be repeated.</p></section>')
refs = page("references/index.html", "Sources and method · 2026", "Sources",
            "Ten documents carry every figure here",
            "Four countries, four regulators and one rule: a figure without a publisher is not published. Every row names the document, its edition and the arithmetic where a number was computed.",
            ref_body, "refs")

for name, html_out in (("index.html", root), ("insights/index.html", ins),
                       ("dashboard/index.html", dash), ("references/index.html", refs)):
    (W / name).parent.mkdir(parents=True, exist_ok=True)
    (W / name).write_text(html_out)
    print("wrote", name)
