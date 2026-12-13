import os, json, urllib.request, urllib.parse, html, math
from collections import Counter
from pathlib import Path

def api(path):
    req = urllib.request.Request("https://api.github.com"+path, headers={"Authorization":"Bearer "+os.environ["HCM_STATS_TOKEN"],"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)

def main():
    if api("/user")["login"] != "hcmtech-ci":
        raise ValueError("Unexpected account")
    totals=Counter()
    page=1
    while True:
        repos=api("/user/repos?affiliation=owner&visibility=all&per_page=100&page="+str(page))
        for repo in repos:
            if repo["owner"]["login"]!="hcmtech-ci" or repo["fork"]:
                continue
            langs=api("/repos/"+urllib.parse.quote(repo["full_name"],safe="/")+"/languages")
            totals.update({k:v for k,v in langs.items() if isinstance(v,int) and v>0})
        if len(repos)<100: break
        page+=1
    total=sum(totals.values())
    if not total: raise ValueError("No language data")
    items=totals.most_common(7)
    rest=total-sum(v for k,v in items)
    if rest: items.append(("Other",rest))
    colors=["#22d3ee","#34d399","#818cf8","#fbbf24","#f97316","#f472b6","#60a5fa","#94a3b8"]
    h=max(250,85+len(items)*23)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="460" height="{h}" viewBox="0 0 460 {h}" role="img" aria-label="Combined public and private language statistics"><rect x="1" y="1" width="458" height="{h-2}" rx="12" fill="#0b1220" stroke="#243447"/><g font-family="Arial,sans-serif"><text x="22" y="32" font-size="18" font-weight="bold" fill="#34d399">Most Used Languages</text><text x="22" y="52" font-size="11" fill="#94a3b8">PUBLIC + PRIVATE / OWNED NON-FORK REPOSITORIES</text>']
    radius=65
    circumference=2*math.pi*radius
    offset=0
    cy=(h+50)/2
    for i,(name,count) in enumerate(items):
        pct=count/total*100
        length=count/total*circumference
        color=colors[i]
        y=80+i*23
        parts.append(f'<circle cx="23" cy="{y-4}" r="5" fill="{color}"/><text x="35" y="{y}" fill="#cbd5e1" font-size="12">{html.escape(name[:25])} {pct:.1f}%</text>')
        parts.append(f'<circle cx="350" cy="{cy}" r="{radius}" fill="none" stroke="{color}" stroke-width="24" stroke-dasharray="{length:.5f} {circumference-length:.5f}" stroke-dashoffset="{-offset:.5f}" transform="rotate(-90 350 {cy})"/>')
        offset+=length
    parts.append('</g></svg>')
    Path("assets").mkdir(exist_ok=True)
    Path("assets/languages.svg").write_text("".join(parts),encoding="utf-8")

if __name__=="__main__":
    try:
        main()
    except Exception:
        raise SystemExit("Language refresh failed; previous chart preserved. Check token access and API availability.")
