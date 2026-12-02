"""Family and Target search adapter for the two C5 variants."""
from pathlib import Path
import json

HERE=Path(__file__).resolve().parent
RUNNER=HERE/"search_runner.py"

def search_options(*,context="family",**_kwargs):
    if context not in {"family","target"}: raise ValueError(context)
    return json.loads((HERE/"plugin.json").read_text())["search_options"][context]

def _cmd(*,python,db,mode,source_flag,source_value,options):
    variant=str(options.get("variant_id") or options.get("plugin_variant") or options.get("variant") or "second")
    cmd=[str(python),str(RUNNER),"--db",str(db),"--mode",mode,source_flag,str(source_value),"--variant",variant,
         "--stages",str(options.get("stages") or ("1000,10000,100000" if mode=="family" else "1000,10000,100000,1000000")),
         "--timeout",str(int(options.get("timeout",20 if mode=="family" else 30))),
         "--max-points",str(int(options.get("max_points",32 if mode=="family" else 64))),
         "--model-prep-timeout",str(int(options.get("model_prep_timeout",10 if mode=="family" else 15)))]
    if options.get("include_generic",True): cmd.append("--include-generic")
    if options.get("ratpoints"): cmd += ["--ratpoints",str(options["ratpoints"])]
    return cmd

def build_family_search_command(*,python,db,candidate_file,options):
    return _cmd(python=python,db=db,mode="family",source_flag="--input",source_value=candidate_file,options=options)

def build_target_search_command(*,python,db,curve_id,options):
    return _cmd(python=python,db=db,mode="target",source_flag="--curve-id",source_value=int(curve_id),options=options)
