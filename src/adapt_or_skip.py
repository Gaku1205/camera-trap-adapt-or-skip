"""BioCLIP 2版: 最初のAI = 何も学んでない強いAI(動物の名前だけで当てる)。
学び直し候補 = そのカメラの正解つき写真で、動物ごとの見本(画像の平均)を足したAI。
写真の見本は名前より強く効くので、見本がある動物に答えが偏る → 学び直すとかえって悪くなることもある(論文の状況に近い)。
使い方: python adapt_bio.py bioclip_feats.npz [cum|recent]"""
import numpy as np, json, sys
Z = np.load(sys.argv[1], allow_pickle=True)
MODE = sys.argv[2] if len(sys.argv) > 2 else "cum"
F = Z["feats"].astype(np.float32); F /= np.linalg.norm(F, axis=1, keepdims=True)
TX = Z["text"].astype(np.float32); TX /= np.linalg.norm(TX, axis=1, keepdims=True)
y = Z["y"]; cam = Z["cams"].astype(str); CAMS = list(dict.fromkeys(cam)); K = len(Z["labels"])
TEMP = 50.0; NB = 10; W_TEXT = 5.0

def setup(T):
    def f(c, t):
        ii = np.where(cam == c)[0]; Wn = len(ii) // T
        return ii[t * Wn:(t + 1) * Wn]
    return f

def build(tr, drop=None):
    P = TX.copy()
    for k in range(K):
        m = tr[y[tr] == k]
        if drop is not None: m = m[m != drop]
        if len(m): P[k] = F[m].sum(0) + W_TEXT * TX[k]
    return P / np.linalg.norm(P, axis=1, keepdims=True)

def train_idx(c, upto, idx):
    if upto <= 0: return np.array([], int)
    return idx(c, upto - 1) if MODE == "recent" else np.concatenate([idx(c, s) for s in range(upto)])

def signals(c, t, D, idx):
    ii = idx(c, t); C = build(train_idx(c, t, idx))
    s = F[ii] @ D.T; p = np.exp(TEMP * (s - s.max(1, keepdims=True))); p /= p.sum(1, keepdims=True)
    pd, pc = s.argmax(1), (F[ii] @ C.T).argmax(1); dis = pd != pc
    prev = idx(c, t - 1); tr = train_idx(c, t, idx)
    okD = (F[prev] @ D.T).argmax(1) == y[prev]
    okC = np.array([(F[j] @ build(tr, drop=j).T).argmax() == y[j] for j in prev])  # 1個抜き
    votes = 0.0
    for k in np.where(dis)[0]:
        nb = np.argsort(-(F[prev] @ F[ii[k]]))[:NB]
        votes += np.sign(okC[nb].mean() - okD[nb].mean())
    return dict(msp=float(p.max(1).mean()), dist=float((1 - s.max(1)).mean()), disrate=float(dis.mean()),
                votes=votes, none=not dis.any(), aD=float((pd == y[ii]).mean()), aC=float((pc == y[ii]).mean())), C

def run(policy, T, th=None, seed=0):
    idx = setup(T); rng = np.random.default_rng(seed); out = {}
    for c in CAMS:
        D = TX.copy(); right, accs = [], []
        for t in range(1, T):
            sg, C = signals(c, t, D, idx)
            if policy == "random": a = rng.random() < 0.5
            elif policy == "always": a = True
            elif policy == "never": a = False
            elif policy == "oracle": a = sg["aC"] > sg["aD"]
            elif policy == "yours": a = sg["votes"] > 0
            else:
                key, low = policy; a = (sg[key] < th[c]) if low else (sg[key] > th[c])
            if sg["aC"] != sg["aD"]: right.append(a == (sg["aC"] > sg["aD"]))
            accs.append(sg["aC"] if a else sg["aD"])
            if a: D = C
        out[c] = (right, float(np.mean(accs)))
    return out

def loco(key, low, T):
    idx = setup(T); rows = []
    for c in CAMS:
        D = TX.copy()
        for t in range(1, T):
            sg, C = signals(c, t, D, idx); rows.append((c, sg[key], sg["aC"] > sg["aD"], sg["aC"] != sg["aD"]))
            if sg["aC"] > sg["aD"]: D = C
    th = {}
    for c in CAMS:
        tr = [r for r in rows if r[0] != c and r[3]]; vals = sorted(set(r[1] for r in tr))
        th[c] = max(vals, key=lambda v: np.mean([((r[1] < v) if low else (r[1] > v)) == r[2] for r in tr]))
    return th

if __name__ == "__main__":
    print("何も学ばない強いAIの正解率:", float(((F @ TX.T).argmax(1) == y).mean()))
    NAMES = {"random": "ランダム", "never": "いつも見送る", "always": "いつも学び直す",
             ("msp", True): "自信が低いと学び直す", ("dist", False): "いつもと違うと学び直す",
             "yours": "君の作戦", "oracle": "正解を知ってる場合"}
    allres = {}
    for T in (4, 6, 10, 15):
        res = {}
        for pol, nm in NAMES.items():
            if pol == "random":
                outs = [run(pol, T, seed=s) for s in range(30)]
                r = np.mean([np.mean(sum((o[c][0] for c in CAMS), [])) for o in outs]); a = np.mean([np.mean([o[c][1] for c in CAMS]) for o in outs]); pc = None
            else:
                th = loco(*pol, T) if isinstance(pol, tuple) else None
                o = run(pol, T, th); r = np.mean(sum((o[c][0] for c in CAMS), [])); a = np.mean([o[c][1] for c in CAMS]); pc = [o[c][1] for c in CAMS]
            res[nm] = dict(right=float(r), acc=float(a), percam=pc)
        n = len(sum((run("oracle", T)[c][0] for c in CAMS), []))
        print(f"=== {MODE} / 期間{T}個 / 差がついた判断 約{n}回")
        for nm, v in res.items(): print(f"  {nm:14s} 判断 {v['right']*100:5.1f}%  使ったAIの平均正解率 {v['acc']*100:5.1f}%")
        allres[T] = res
    json.dump({str(k): v for k, v in allres.items()}, open(f"bio_{MODE}.json", "w"), ensure_ascii=False)
