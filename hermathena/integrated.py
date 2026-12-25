import json
from golden_dawn import CORRESPONDENCES
from hermathena.mercury import load
from hermathena.pallas import analyze

def build_relation_graph(nodes, labels, edges):
    ids={n["id"]:f"n{i}" for i,n in enumerate(nodes)}
    lines=["graph G {"]
    for key,label in labels.items(): lines.append(ids[key]+" [label="+json.dumps(label)+"];")
    for i,e in enumerate(edges[:120]):
        if e["kind"]=="adjacent decan analogy":
            # A four-card relation is not a direct link between two cards.
            hub=f"relation{i}"
            lines.append(hub+' [shape=diamond,label="Decan analogy"];')
            for evidence in e["evidence"]:
                for side in ("left","right"):
                    for witness in evidence[side]["cards"]:
                        lines.append(hub+" -- "+ids[witness]+" [style=dashed];")
        else:
            lines.append(ids[e["source"]]+" -- "+ids[e["target"]]+" [label="+json.dumps(e["kind"])+"];")
    lines.append("}")
    return "\n".join(lines)

def render_structural(payload):
    import streamlit as st
    try:
        current=load(json.dumps(payload),CORRESPONDENCES)
    except (ValueError, KeyError, TypeError) as exc:
        st.warning("Structural analysis unavailable: "+str(exc))
        return
    sessions={current["id"]:current}
    for file in st.file_uploader("Compare previous readings (optional)",type=["json","txt"],accept_multiple_files=True,key="structural_compare"):
        try:
            other=load(file.getvalue().decode("utf-8-sig"),CORRESPONDENCES)
            if other["id"] in sessions:
                st.caption("Equivalent revealed content already included; duplicate comparison skipped.")
                continue
            sessions[other["id"]]=other
        except (ValueError,KeyError,TypeError) as exc:
            st.warning(str(exc))
    result=analyze(list(sessions.values()))
    nodes=result["nodes"]
    labels={n["id"]:f'{n["display_name"]} · Q{n["question"]}/P{n["position"]}/{n["ordinal"]} · {n["session"][:6]}' for n in nodes}
    st.caption("Computed symbolic relations, not interpretive conclusions.")
    for session in sessions.values():
        for warning in session["warnings"]: st.caption(warning)
    kinds=sorted({e["kind"] for e in result["edges"]})
    selected=st.multiselect("Relations",kinds,default=[k for k in kinds if k in ("clarification","reciprocal role exchange","adjacent decan analogy")],key="structural_kinds")
    fields=sorted({k for n in nodes for k in n["fields"]} | {v["attribute"] for e in result["edges"] if isinstance(e["evidence"],list) for v in e["evidence"] if isinstance(v,dict) and "attribute" in v})
    field=st.selectbox("Attribute",["All"]+fields,key="structural_field")
    edges=[e for e in result["edges"] if e["kind"] in selected and (field=="All" or isinstance(e["evidence"],list) and any((isinstance(v,dict) and v.get("attribute")==field) or (isinstance(v,(tuple,list)) and v[0]==field) for v in e["evidence"]))]
    values=sorted({str(n["fields"][field]["value"]) for n in nodes if field in n["fields"]} | {str(v["value"]) for e in result["edges"] if isinstance(e["evidence"],list) for v in e["evidence"] if isinstance(v,dict) and v.get("attribute")==field and "value" in v})
    if field!="All":
        value=st.selectbox("Attribute value",["All"]+values,key="structural_value")
        if value!="All":
            edges=[e for e in edges if any(isinstance(v,dict) and v.get("attribute")==field and (str(v.get("value"))==value or any(isinstance(v.get(side),dict) and str(v[side].get("value"))==value for side in ("left","right"))) for v in e["evidence"])]
    st.caption(f"{len(edges)} matching connections. The registry retains all computed relations.")
    if len(edges)>120:
        st.caption("Graph limited to the first 120 matching connections. Narrow the filters to inspect other connections.")
    st.graphviz_chart(build_relation_graph(nodes, labels, edges))
    if edges:
        index=st.selectbox("Inspect connection",range(len(edges)),format_func=lambda i:labels[edges[i]["source"]]+" / "+labels[edges[i]["target"]]+" · "+edges[i]["kind"])
        connection=edges[index]
        st.json(connection["evidence"])
        with st.expander("Source cards"):
            witness_ids={connection["source"],connection["target"]}
            if connection["kind"]=="adjacent decan analogy":
                for evidence in connection["evidence"]:
                    for side in ("left","right"):
                        witness_ids.update(evidence[side]["cards"])
            st.json([n for n in nodes if n["id"] in witness_ids])
    with st.expander("Comparison matrix"):
        from collections import Counter
        counts={}
        for session in sessions.values():
            for n in session["nodes"]:
                key=(session["id"],n["question"])
                counter=counts.setdefault(key,Counter())
                for attr, evidence in n["fields"].items():
                    if field=="All" or attr==field:
                        counter[attr+": "+str(evidence["value"])]+=1
        columns={f"{sid[:6]} / Q{q}":c for (sid,q),c in counts.items()}
        attributes=sorted({a for c in columns.values() for a in c})
        st.dataframe([{"Attribute":a,**{label:c[a] for label,c in columns.items()}} for a in attributes],hide_index=True)
        st.caption("Counts of documented attributes per spread; zero means no recorded occurrence.")
    with st.expander("Microsystem relation matrix"):
        from collections import defaultdict
        pairs=defaultdict(set)
        for p in result["patterns"]:
            if p["kind"] == "adjacent decan analogy":
                continue  # Four-card relation, not a two-microsystem relation.
            pairs[frozenset((p["left"],p["right"]))].add(p["kind"])
        mains=[n for n in nodes if n["role"]=="main"]
        if len(mains)>40:
            st.caption("Select up to 40 microsystems for the matrix.")
        chosen=st.multiselect("Microsystems",[n["id"] for n in mains],default=[n["id"] for n in mains[:15]],format_func=lambda k:labels[k],max_selections=40,key="structural_matrix_groups")
        st.dataframe([{"Microsystem":labels[a],**{labels[b]:("—" if a==b else "; ".join(sorted(pairs[frozenset((a,b))])) or "No detected pattern") for b in chosen}} for a in chosen],hide_index=True)
    with st.expander("Structural patterns"):
        st.json(result["patterns"])
    st.download_button("Export pattern registry",json.dumps(result,ensure_ascii=False,indent=2),"hermathena-patterns.json","application/json")
