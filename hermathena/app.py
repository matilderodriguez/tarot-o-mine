import sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import streamlit as st
from golden_dawn import CORRESPONDENCES
from mercury import load
from card_art import artwork_url, thoth_artwork_url, CARD_FILES
from ai_reading import deck_display_name
from pallas import analyze

st.set_page_config(page_title="HERMATHENA",layout="wide")
st.title("HERMATHENA · Structural Intelligence")
st.caption("MERCURY / PALLAS · Upright only · Book T reference")
files=st.file_uploader("Import TOM exports",type=["json","txt"],accept_multiple_files=True)
sessions={}
for f in files:
    try:
        s=load(f.getvalue().decode("utf-8-sig"),CORRESPONDENCES)
        if not s["nodes"]:
            st.warning(f"{f.name}: No revealed cards.")
            continue
        sessions[s["id"]]=s
        for w in s["warnings"]: st.warning(w)
    except (ValueError,KeyError,TypeError,AttributeError) as e:
        st.error(f"{f.name}: {e}")
if not sessions:
    st.info("Upload a TOM session or Hermathena prompt to begin.")
    st.stop()
result=analyze(list(sessions.values()))
nodes=result["nodes"]; edges=result["edges"]
tabs=st.tabs(["Spread atlas","Relations","Comparison","Evidence"])
with tabs[0]:
    for s in sessions.values():
        st.subheader("Session "+s["id"])
        questions={}
        for g in s["groups"]:
            if g: questions.setdefault(g[0]["question"],[]).append(g)
        for q,groups in questions.items():
            st.markdown("**"+str(groups[0][0]["question_text"])+"**")
            for start in range(0,len(groups),5):
                cols=st.columns(len(groups[start:start+5]))
                for col,g in zip(cols,groups[start:start+5]):
                    with col:
                        for n in g:
                            st.caption("Main" if n["role"]=="main" else "Clarifier "+str(n["ordinal"]))
                            local = Path(__file__).resolve().parents[1] / "static" / ("thoth" if n["tradition"] == "Thoth" else "cards") / (Path(CARD_FILES[n["card"]]).stem + ".webp" if n["tradition"] == "Thoth" else CARD_FILES[n["card"]])
                            url = thoth_artwork_url(n["card"]) if n["tradition"] == "Thoth" else artwork_url(n["card"])
                            st.image(str(local) if local.is_file() else url, width="stretch")
                            st.write(deck_display_name(n["card"], n["tradition"]))
                            st.caption(" · ".join(str(v["value"]) for v in n["fields"].values()))
with tabs[1]:
    kinds=sorted({e["kind"] for e in edges})
    selected=st.multiselect("Relationship types",kinds,default=kinds)
    attrs=sorted({k for n in nodes for k in n["fields"]})
    attr=st.selectbox("Attribute",["All"]+attrs)
    visible=[e for e in edges if e["kind"] in selected and (attr=="All" or isinstance(e["evidence"],list) and any(isinstance(v,dict) and v.get("attribute")==attr or isinstance(v,(list,tuple)) and v[0]==attr for v in e["evidence"]))]
    labels={n["id"]:deck_display_name(n["card"],n["tradition"])+" · "+n["session"][:6]+" / Q"+str(n["question"])+" / P"+str(n["position"])+" / "+str(n["ordinal"]) for n in nodes}
    def quote(s): return json.dumps(str(s),ensure_ascii=False)
    lines=["graph G {"]
    ids={n["id"]:"n"+str(i) for i,n in enumerate(nodes)}
    for n in nodes: lines.append(ids[n["id"]]+" [label="+quote(labels[n["id"]])+"];")
    for e in visible: lines.append(ids[e["source"]]+" -- "+ids[e["target"]]+" [label="+quote(e["kind"])+"];")
    lines.append("}")
    st.graphviz_chart("\n".join(lines))
    st.dataframe([dict(source=labels[e["source"]],target=labels[e["target"]],relation=e["kind"]) for e in visible],use_container_width=True)
with tabs[2]:
    st.write("Structural patterns, not semantic or predictive conclusions.")
    for p in result["patterns"]:
        with st.expander(p["kind"]+" · "+labels[p["left"]]+" / "+labels[p["right"]]):
            st.json(p)
with tabs[3]:
    node=st.selectbox("Inspect card",nodes,format_func=lambda n:labels[n["id"]])
    st.json(node)
    st.download_button("Export evidence registry",json.dumps(result,ensure_ascii=False,indent=2),"hermathena-evidence.json","application/json")
