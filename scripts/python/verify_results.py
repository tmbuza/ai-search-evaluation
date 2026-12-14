"""Independent count check; does not validate truth or coverage of human coding."""
import csv
from collections import Counter
from itertools import combinations
import json
import sys
from pathlib import Path
root,out=map(Path,sys.argv[1:3])
def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f,delimiter="\t"))
def check(condition, message):
    if not condition:
        raise SystemExit("FAIL: "+message)
s=json.loads((out/"summary.json").read_text())
target=json.loads((root/"study.json").read_text())["target_resource_id"]
runs=read(root/"runs.tsv")
mentions=read(root/"mentions.tsv")
done={r["run_id"] for r in runs if r["status"]=="completed"}
check(s["completed"]==len(done),"completed count")
check(s["target_mentions"]==len({m["run_id"] for m in mentions if m["resource_id"]==target and m["run_id"] in done}),"mention count")
check(s["target_recommendations"]==len({m["run_id"] for m in mentions if m["resource_id"]==target and m["recommended"]=="yes" and m["run_id"] in done}),"recommendation count")
for table,key in [("claims","claims"),("citations","citations")]:
    check(s[key]==dict(Counter(r["verdict"] for r in read(root/(table+".tsv")))),key+" verdict counts")
check(s["relevance"]==dict(Counter(r["relevance"] for r in mentions if r["recommended"]=="yes")),"relevance counts")
for row in read(out/"visibility.tsv"):
    group=[r["run_id"] for r in runs if r["platform"]==row["platform"] and r["prompt_id"]==row["prompt_id"] and r["run_id"] in done]
    hits=sum(any(m["run_id"]==i and m["resource_id"]==target and m["recommended"]=="yes" for m in mentions) for i in group)
    check(int(row["completed"])==len(group) and int(row["target_recommendations"])==hits,"stratum counts")
    check(abs(float(row["recommendation_rate"])-hits/len(group))<1e-12 if group else row["recommendation_rate"]=="","stratum rate")
    similarities=[]
    for a,b in combinations(group,2):
        a_items=[m["resource_id"] for m in mentions if m["run_id"]==a and m["recommended"]=="yes"]
        b_items=[m["resource_id"] for m in mentions if m["run_id"]==b and m["recommended"]=="yes"]
        common=sum(x in b_items for x in a_items)
        union=len(a_items)+len(b_items)-common
        if union: similarities.append(common/union)
    check(int(row["comparable_pairs"])==len(similarities),"pair count")
    check(abs(float(row["mean_jaccard"])-sum(similarities)/len(similarities))<1e-12 if similarities else row["mean_jaccard"]=="","Jaccard similarity")
print("PASS: independently reproduced completed counts, target visibility, verdict counts and stratified recommendation rates and similarity.")
