"""Validate coded responses, then produce descriptive summaries."""
import csv
import json
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

def load(root, name):
    with (root / (name + ".tsv")).open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def require(condition, message):
    if not condition:
        raise ValueError(message)

def unique(rows, keys):
    values = [tuple(r[k] for k in keys) for r in rows]
    require(all(all(v) for v in values) and len(values) == len(set(values)), f"Blank or duplicate key: {keys}")

def write_table(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fields, delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

def main(root, out):
    target = json.loads((root / "study.json").read_text())["target_resource_id"]
    prompts, runs, mentions, claims, citations = [load(root,n) for n in ("prompts","runs","mentions","claims","citations")]
    for rows, keys in [(prompts,["prompt_id"]),(runs,["run_id"]),(runs,["prompt_id","platform","repeat"]),(mentions,["run_id","resource_id"]),(claims,["claim_id"]),(citations,["citation_id"])]:
        unique(rows,keys)
    prompt_ids = {r["prompt_id"] for r in prompts}
    completed = {r["run_id"]:r for r in runs if r["status"]=="completed"}
    for r in runs:
        require(r["prompt_id"] in prompt_ids and r["status"] in {"completed","failed","pending"}, f"Invalid run {r}")
        require(r["review_status"] in {"pending","reviewed"}, f"Invalid review status: {r}")
        if r["status"]=="completed":
            require(r["review_status"]=="reviewed", f"Complete coding review first: {r['run_id']}")
            raw = (root/r["raw_path"]).resolve()
            require(all(r[k] for k in ["timestamp","model","search_mode","raw_path"]) and raw.is_relative_to(root.resolve()) and raw.is_file() and raw.stat().st_size>0, f"Missing raw response or metadata: {r['run_id']}")
    for rows in [mentions,claims,citations]:
        for r in rows:
            require(r["run_id"] in completed, f"Coding refers to non-completed run: {r}")
    for r in mentions:
        require(r["recommended"] in {"yes","no"} and r["relevance"] in {"relevant","not_relevant","unclear"}, f"Invalid mention: {r}")
        require(not r["rank"] or (r["recommended"]=="yes" and r["rank"].isdigit() and int(r["rank"])>0),f"Invalid rank: {r}")
    claim_map = {r["claim_id"]:r for r in claims}
    for r in claims:
        require(r["verdict"] in {"supported","contradicted","unclear"} and r["evidence"] and r["reviewer"],f"Invalid claim: {r}")
    for r in citations:
        require(r["verdict"] in {"supports","does_not_support","unclear"} and r["url"] and r["evidence"] and r["reviewer"],f"Invalid citation: {r}")
        require(r["claim_id"] in claim_map and claim_map[r["claim_id"]]["run_id"]==r["run_id"],f"Invalid citation link: {r}")
    sets = defaultdict(set)
    named = set()
    for r in mentions:
        if r["resource_id"]==target: named.add(r["run_id"])
        if r["recommended"]=="yes": sets[r["run_id"]].add(r["resource_id"])
    groups = defaultdict(list)
    for r in runs: groups[(r["platform"],r["prompt_id"])].append(r)
    stats=[]
    for (platform,prompt), g in sorted(groups.items()):
        ids=[r["run_id"] for r in g if r["status"]=="completed"]
        n=len(ids); hit=sum(i in named for i in ids); rec=sum(target in sets[i] for i in ids)
        pairs=[len(sets[a]&sets[b])/len(sets[a]|sets[b]) for a,b in combinations(ids,2) if sets[a]|sets[b]]
        stats.append(dict(platform=platform,prompt_id=prompt,scheduled=len(g),completed=n,target_mentions=hit,target_recommendations=rec,mention_rate=hit/n if n else "",recommendation_rate=rec/n if n else "",comparable_pairs=len(pairs),mean_jaccard=sum(pairs)/len(pairs) if pairs else ""))
    out.mkdir(parents=True,exist_ok=True)
    write_table(out/"visibility.tsv",["platform","prompt_id","scheduled","completed","target_mentions","target_recommendations","mention_rate","recommendation_rate","comparable_pairs","mean_jaccard"],stats)
    summary={"target":target,"run_status":dict(Counter(r["status"] for r in runs)),"completed":len(completed),"target_mentions":len(named),"target_recommendations":sum(target in sets[i] for i in completed),"relevance":dict(Counter(r["relevance"] for r in mentions if r["recommended"]=="yes")),"claims":dict(Counter(r["verdict"] for r in claims)),"citations":dict(Counter(r["verdict"] for r in citations))}
    resource_rows=[]
    for (platform,prompt), g in sorted(groups.items()):
        ids=[r["run_id"] for r in g if r["status"]=="completed"]
        observed={m["resource_id"] for m in mentions} | {target}
        for resource in sorted(observed):
            hits=sum(resource in sets[i] for i in ids)
            resource_rows.append(dict(platform=platform,prompt_id=prompt,resource_id=resource,completed=len(ids),recommended=hits,rate=hits/len(ids) if ids else ""))
    write_table(out/"resources.tsv",["platform","prompt_id","resource_id","completed","recommended","rate"],resource_rows)
    evidence=Counter()
    for kind,rows in [("relevance",[m for m in mentions if m["recommended"]=="yes"]),("claim",claims),("citation",citations)]:
        for r in rows:
            run=completed[r["run_id"]]
            resource=claim_map[r["claim_id"]]["resource_id"] if kind=="citation" else r["resource_id"]
            verdict=r["relevance"] if kind=="relevance" else r["verdict"]
            evidence[(run["platform"],run["prompt_id"],resource,kind,verdict)]+=1
    fields=["platform","prompt_id","resource_id","measure","verdict","count"]
    write_table(out/"evidence.tsv",fields,[dict(zip(fields,(*key,n))) for key,n in sorted(evidence.items())])
    (out/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))
