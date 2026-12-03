"""Convert a ComfyUI UI-workflow JSON to API prompt format using /object_info.
Resolves KJNodes SetNode/GetNode, skips notes/previews, keeps only nodes reachable from outputs."""
import json, sys, urllib.request

SKIP = {"Note", "MarkdownNote", "PreviewAny", "SetNode", "GetNode", "Reroute"}
WIDGET_PRIMS = {"INT", "FLOAT", "STRING", "BOOLEAN", "COMBO"}
CONTROL = {"fixed", "randomize", "increment", "decrement"}

def convert(ui, info, outputs):
    nodes = {n["id"]: n for n in ui["nodes"]}
    links = {l[0]: l for l in ui["links"]}  # id -> [id, from, from_slot, to, to_slot, type]
    setters = {}
    for n in ui["nodes"]:
        if n["type"] == "SetNode":
            lk = n["inputs"][0].get("link")
            setters[n["widgets_values"][0]] = lk

    def src_of(link_id):
        """follow a link back through Get/Set/Reroute nodes to a real (node, slot)."""
        l = links[link_id]
        fn = nodes[l[1]]
        if fn["type"] == "GetNode":
            return src_of(setters[fn["widgets_values"][0]])
        if fn["type"] == "Reroute":
            return src_of(fn["inputs"][0]["link"])
        return [str(l[1]), l[2]]

    api = {}
    for n in ui["nodes"]:
        t = n["type"]
        if t in SKIP or n.get("mode", 0) in (2, 4):
            continue
        if t not in info:
            print("WARN skip node type missing on server:", t, n["id"]); continue
        spec = info[t]["input"]
        order = list(spec.get("required", {}).items()) + list(spec.get("optional", {}).items())
        linked = {i["name"]: i.get("link") for i in n.get("inputs", []) if i.get("link") is not None}
        inputs = {}
        wv = n.get("widgets_values", [])
        if isinstance(wv, dict):
            for k, v in wv.items():
                if k in dict(order):
                    inputs[k] = v
        else:
            idx = 0
            for name, s in order:
                typ = s[0] if isinstance(s, (list, tuple)) else s
                is_widget = isinstance(typ, list) or typ in WIDGET_PRIMS
                if not is_widget:
                    continue
                if idx >= len(wv):
                    break
                val = wv[idx]; idx += 1
                if name not in linked:
                    inputs[name] = val
                if typ == "INT" and ("seed" in name) and idx < len(wv) and wv[idx] in CONTROL:
                    idx += 1
        for name, lk in linked.items():
            inputs[name] = src_of(lk)
        api[str(n["id"])] = {"class_type": t, "inputs": inputs}
    # keep only nodes reachable from outputs
    keep, stack = set(), [str(o) for o in outputs]
    while stack:
        k = stack.pop()
        if k in keep or k not in api: continue
        keep.add(k)
        for v in api[k]["inputs"].values():
            if isinstance(v, list) and len(v) == 2 and isinstance(v[0], str):
                stack.append(v[0])
    return {k: v for k, v in api.items() if k in keep}

if __name__ == "__main__":
    ui = json.load(open(sys.argv[1]))
    info = json.load(urllib.request.urlopen("http://127.0.0.1:8188/object_info"))
    outs = [int(x) for x in sys.argv[3].split(",")]
    json.dump(convert(ui, info, outs), open(sys.argv[2], "w"), indent=1)
    print("ok", sys.argv[2])
