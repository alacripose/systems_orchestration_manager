import importlib.util, pathlib, json
HERE=pathlib.Path(__file__).resolve().parent
WT=HERE.parents[1]
spec=importlib.util.spec_from_file_location("split_lib", WT/"probes/T-EMBER-0011/split_lib.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
print(json.dumps({"selftest": m.selftest()}, default=str, indent=1))
