"""Real numbers for the simulator window.   python lab_data.py <folder with C_fear/ and C_final/ from sim/live.py> <lab.json>

Learning curves of two real runs, and a readable slice of the real brain (31 > 128 > 128 > 2) before and after its first 25 updates.
"""
import io, json, pickle, sys, zipfile
import numpy as np


def weights(pt):
    """Read a PyTorch file without PyTorch: it is a zip with one pickle and the raw numbers."""
    z = zipfile.ZipFile(pt); top = z.namelist()[0].split("/")[0]
    class U(pickle.Unpickler):
        def find_class(s, m, n): return (lambda st, off, size, stride, *a: st[off:off + int(np.prod(size, dtype=int))].reshape(size)) if n == "_rebuild_tensor_v2" else type("D", (dict,), {}) if n == "OrderedDict" else (lambda *a: a[0]) if n == "_rebuild_parameter" else type(n, (), {})
        def persistent_load(s, p): return np.frombuffer(z.read(f"{top}/data/{p[2]}"), {"FloatStorage": np.float32, "LongStorage": np.int64}.get(getattr(p[1], "__name__", ""), np.float32))
    return U(io.BytesIO(z.read(f"{top}/data.pkl"))).load()


if __name__ == "__main__":
    S, out = sys.argv[1:3]; log = lambda d: [json.loads(l) for l in open(f"{S}/{d}/log.jsonl")]; r = np.random.default_rng(4)
    A, B = weights(f"{S}/C_fear/ckpt_00000.pt"), weights(f"{S}/C_fear/ckpt_00025.pt"); print({k: v.shape for k, v in A.items()})
    i, h, g = np.sort(r.choice(31, 16, False)), np.sort(r.choice(128, 18, False)), np.sort(r.choice(128, 18, False)); net = []
    for a, rows, cols in (("pi.0.weight", h, i), ("pi.2.weight", g, h), ("pi.4.weight", np.arange(2), g)):
        x, y = A[a][np.ix_(rows, cols)], B[a][np.ix_(rows, cols)]; k = 1 / np.abs(np.r_[x.ravel(), y.ravel()]).max(); net.append(dict(before=np.round(x * k, 3).tolist(), after=np.round(y * k, 3).tolist()))
    keep = lambda L, n: [dict(it=d["it"], hit=d["hit"], crossed=d["crossed"], pavement=d["end_on_pavement"]) for d in L if d["it"] <= n]
    json.dump(dict(net=net, fear=keep(log("C_fear"), 40), final=keep(log("C_final"), 120)), open(out, "w")); print("fear", keep(log("C_fear"), 40)[-1], "final", keep(log("C_final"), 120)[-1])
