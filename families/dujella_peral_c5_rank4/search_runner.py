"""Write-free exact-point search for Dujella–Peral C5 specializations."""
from __future__ import annotations
import argparse, importlib.util, json, os, sqlite3, sys
from pathlib import Path
from sage.all import EllipticCurve, QQ

HERE=Path(__file__).resolve().parent
if str(HERE.parent.parent.parent) not in sys.path: sys.path.insert(0,str(HERE.parent.parent.parent))
from rank42.model_points import map_points_exact
from rank42.model_prep import ModelPrepFailure,ModelPrepTimeout,run_global_minimal_model
from rank42.plugin_geometry_result import RESULT_ENV,SCHEMA
from rank42.ratpoints import RatpointsFailure,RatpointsNotFound,RatpointsTimeout,probe_version,run_ratpoints
from rank42.search_models import completed_square_polynomial,recover_weierstrass_y

def _family(variant):
    if variant not in {"first","second"}: raise ValueError("variant must be first or second")
    path=HERE/"variants"/(variant+".py")
    spec=importlib.util.spec_from_file_location("dp_c5_"+variant,path); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def _stages(s):
    out=sorted({int(x.strip()) for x in str(s).split(",") if x.strip()})
    if not out or out[0]<=0: raise argparse.ArgumentTypeError("positive stages required")
    return out

def parse_args(argv=None):
    p=argparse.ArgumentParser(); p.add_argument("--db",required=True); p.add_argument("--mode",choices=["family","target"],required=True)
    g=p.add_mutually_exclusive_group(required=True); g.add_argument("--input"); g.add_argument("--curve-id",type=int)
    p.add_argument("--variant",choices=["first","second"],default="second"); p.add_argument("--stages",type=_stages,default=_stages("1000,10000,100000"))
    p.add_argument("--timeout",type=int,default=20); p.add_argument("--max-points",type=int,default=32); p.add_argument("--model-prep-timeout",type=int,default=10)
    p.add_argument("--ratpoints"); p.add_argument("--include-generic",action="store_true"); return p.parse_args(argv)

def _subject(a):
    con=sqlite3.connect(a.db); con.row_factory=sqlite3.Row
    try:
        if a.mode=="family":
            rec=next(json.loads(s) for s in Path(a.input).read_text().splitlines() if s.strip())
            cid=int(rec["_candidate_id"]); hit=con.execute("SELECT curve_id FROM candidates WHERE id=?",(cid,)).fetchone()
            if hit is None or hit["curve_id"] is None: raise ValueError("candidate is not attached to a curve")
            cid=int(hit["curve_id"]); k=QQ(rec.get("t") or (QQ(rec["a"])/QQ(rec["b"])))
        else: cid=int(a.curve_id); k=None
        row=con.execute("SELECT id,parameter,a_invariants_json FROM curves WHERE id=?",(cid,)).fetchone()
        if row is None or not row["a_invariants_json"]: raise ValueError("curve unavailable")
        if k is None: k=QQ(str(row["parameter"]))
        return cid,k,EllipticCurve(QQ,[QQ(str(v)) for v in json.loads(row["a_invariants_json"])])
    finally: con.close()

def _search_model(E,timeout):
    if timeout<=0: return E,lambda P:E(P),"stored",None
    try:
        r=run_global_minimal_model(E.a_invariants(),timeout=timeout); Em=EllipticCurve(QQ,[QQ(str(v)) for v in r["a_invariants"]]); iso=Em.isomorphism_to(E)
        return Em,lambda P:iso(P),"minimal",r.get("runtime")
    except (ModelPrepFailure,ModelPrepTimeout,ArithmeticError,ValueError) as exc: return E,lambda P:E(P),"stored",repr(exc)

def build_result(a):
    cid,k,E=_subject(a); fam=_family(a.variant); points=[]; seen=set(); generic=0; ge=None
    def append(P):
        if P.is_zero(): return False
        q=-P; key=min((str(P[0]),str(P[1])),(str(q[0]),str(q[1])))
        if key in seen: return False
        seen.add(key); points.append(P); return True
    if a.include_generic:
        try:
            Ef=fam.curve(k)
            for P in map_points_exact(Ef,E,fam.generic_section_points(k)):
                if append(P): generic+=1
        except Exception as exc: ge=repr(exc)
    rows=[]; extras=0; partial=False; model="skipped"; prep=None
    if a.max_points>0:
        Es,to_stored,model,prep=_search_model(E,a.model_prep_timeout); ainvs=list(Es.a_invariants()); poly=completed_square_polynomial(ainvs)
        try: rp=probe_version(a.ratpoints)
        except (RatpointsNotFound,RatpointsTimeout) as exc: rp=None; partial=True; rows.append({"status":"ratpoints_unavailable","error":repr(exc)})
        if rp:
            for h in a.stages:
                if extras>=a.max_points: break
                try: rr=run_ratpoints(poly,h,executable=rp["executable"],timeout=max(1,a.timeout))
                except (RatpointsTimeout,RatpointsFailure) as exc: partial=True; rows.append({"stage":h,"status":"error","error":repr(exc)}); continue
                added=0
                for raw in rr["points"]:
                    try:
                        x=QQ(str(raw.x)); y=QQ(str(recover_weierstrass_y(ainvs,x,QQ(str(raw.y))))); P=E(to_stored(Es(x,y)))
                    except Exception: continue
                    if append(P): added+=1; extras+=1
                    if extras>=a.max_points: break
                rows.append({"stage":h,"status":"completed","ratpoints_total":len(rr["points"]),"new_exact":added})
    return {"schema":SCHEMA,"status":"partial" if partial else "completed","engine":"dujella_peral_c5_rank4_search","engine_version":"0.1.0","algorithm":"four_published_sections_plus_completed_square_ratpoints","points":[[str(P[0]),str(P[1])] for P in points],"artifacts":[],"metadata":{"result_source":"typed_artifact","plugin_id":"dujella_peral_c5_rank4","variant_id":a.variant,"mode":a.mode,"curve_id":cid,"parameter":str(k),"generic_sections_returned":generic,"generic_section_error":ge,"ratpoints_extras_returned":extras,"search_model":model,"model_prep_detail":prep,"stages":rows,"torsion_family":"C5","scientific_write_policy":"core_validated_artifacts_only"}}

def main(argv=None):
    a=parse_args(argv); r=build_result(a); out=os.environ.get(RESULT_ENV)
    if out: Path(out).write_text(json.dumps(r,sort_keys=True,indent=2)+"\n")
    print("DUJELLA_PERAL_C5_RESULT="+json.dumps({"status":r["status"],"points":len(r["points"]),"curve_id":r["metadata"]["curve_id"]}),flush=True)

if __name__=="__main__": main()
