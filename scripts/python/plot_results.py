"""Generate standalone SVG figures (no external dependencies)."""
import csv,json,sys
from pathlib import Path
from xml.sax.saxutils import escape

def plot(path,title,rows,maximum,percent=False):
    width=850; height=max(180,120+len(rows)*52)
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">', '<rect width="100%" height="100%" fill="white"/>',
           f'<text x="22" y="36" font-family="Arial" font-size="23" font-weight="bold" fill="#174454">{escape(title)}</text>']
    for j,(label,val,detail) in enumerate(rows):
        y=78+j*52
        parts.append(f'<text x="22" y="{y+18}" font-family="Arial" font-size="15" fill="#173642">{escape(label)}</text>')
        if val is not None:
            parts.append(f'<rect x="260" y="{y}" width="380" height="24" rx="3" fill="#e8edf0"/>')
            parts.append(f'<rect x="260" y="{y}" width="{380*val/maximum:.2f}" height="24" rx="3" fill="#176b75"/>')
        parts.append(f'<text x="650" y="{y+18}" font-family="Arial" font-size="15" fill="#173642">{escape(detail)}</text>')
    if not rows:
        parts.append('<text x="22" y="90" font-family="Arial" font-size="17">No reviewed observations available.</text>')
    parts.append('</svg>')
    path.write_text('\n'.join(parts))
def main(out,fig):
    fig.mkdir(parents=True,exist_ok=True)
    with (out/'visibility.tsv').open() as f: rows=list(csv.DictReader(f,delimiter='\t'))
    s=json.loads((out/'summary.json').read_text())
    vis=[]; consistency=[]
    for r in rows:
        label=r['platform']+' / '+r['prompt_id']
        rate=float(r['recommendation_rate']) if r['recommendation_rate'] else None
        vis.append((label,rate,f"{r['target_recommendations']}/{r['completed']} ({rate:.1%})" if rate is not None else 'Unavailable'))
        j=float(r['mean_jaccard']) if r['mean_jaccard'] else None
        consistency.append((label,j,f"{j:.3f} ({r['comparable_pairs']} pairs)" if j is not None else 'Unavailable'))
    plot(fig/'visibility.svg','Target recommendation frequency',vis,1)
    plot(fig/'consistency.svg','Mean Jaccard similarity',consistency,1)
    counts=s['claims']; total=sum(counts.values())
    plot(fig/'claims.svg','Factual claim verdicts',[(k.replace('_',' ').title(),counts.get(k,0),f'{counts.get(k,0)}/{total}') for k in ('supported','contradicted','unclear')] if total else [],max(total,1))
if __name__=='__main__': main(Path(sys.argv[1]),Path(sys.argv[2]))
