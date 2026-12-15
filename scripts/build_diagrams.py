"""Render explicit logical architecture graphs using the Graphviz dot executable."""
from pathlib import Path
import json, subprocess, textwrap
ROOT = Path(__file__).resolve().parents[1]
GRAPHS = json.loads((ROOT/"architecture.json").read_text(encoding='utf-8'))
DEST = ROOT/"assets/diagrams"
DEST.mkdir(parents=True,exist_ok=True)
COLORS = {"Input":("#eef3f1","#648479"),"Processing":("#f9f6f0","#b7a58e"),"Decision":("#f7e7d8","#a45734"),"Storage":("#e5ebf1","#627a96"),"External":("#f6e8f1","#916078"),"Output":("#dce9e1","#4e7a62")}
def q(s): return json.dumps(s,ensure_ascii=False)
def render(graph,path):
    rows=['digraph architecture {',
          f'graph [rankdir={graph["direction"]}, bgcolor="#fffdfa", pad=0.25, nodesep=0.30, ranksep=0.43, splines=polyline, dpi=145, fontname="DejaVu Sans", outputorder=edgesfirst];',
          'node [shape=box, style="filled,rounded", fontname="DejaVu Sans", fontsize=12, fontcolor="#233530", penwidth=1.3, margin="0.14,0.10"];',
          'edge [fontname="DejaVu Sans", fontsize=9, color="#60746f", fontcolor="#42544e", arrowsize=0.68, penwidth=1.15];']
    for node in graph["nodes"]:
        fill, stroke = COLORS[node["group"]]
        label = "\\n".join(textwrap.wrap(node["label"],width=34,break_long_words=False,break_on_hyphens=False))
        shape={"Decision":"hexagon","Storage":"cylinder"}.get(node["group"],"box")
        rows.append(f'{q(node["id"])} [label="{label}", shape={shape}, fillcolor="{fill}", color="{stroke}"];')
    for edge in graph["edges"]:
        label=q(edge["label"])
        style="dashed" if edge["optional"] else "solid"
        rows.append(f'{q(edge["from"])} -> {q(edge["to"])} [label={label}, style={style}];')
    rows.append("}")
    path.with_suffix(".dot").write_text("\n".join(rows)+"\n",encoding="utf-8")
    subprocess.run(["dot","-Tpng",str(path.with_suffix(".dot")),"-o",str(path.with_suffix(".png"))],check=True)
for slug, graphs in GRAPHS.items():
    for index, graph in enumerate(graphs,1):
        render(graph, DEST/f"{slug}-{index}")
