"""部品を1つずつ外して試す（アブレーション）。事前登録の外の追加分析。
使い方: python src/ablation.py data/xxx.npz [recent|cum] out.json
adapt_or_skip.py と同じ手順・同じパラメータで、「学び直すか」の決め方だけを変える。
  yours      : 意見が割れた写真だけ、似た写真 NB 枚での成績で投票（今回の方法, NB=10）
  yours_nbK  : 同じで、似た写真を K 枚にする
  global     : 直前の期間全体で、学び直したAI（1個抜き）の正解率が今のAIより高ければ学び直す
  all_votes  : 意見が割れていない写真も含めて、全部の新しい写真で投票する
  global_noloo : global と同じだが、学び直したAIの成績を「1個抜き」せずに測る（自分が学んだ写真で採点する）
"""
import numpy as np, json, sys
Z = np.load(sys.argv[1], allow_pickle=True)
MODE = sys.argv[2]; OUT = sys.argv[3]
F = Z["feats"].astype(np.float32); F /= np.linalg.norm(F, axis=1, keepdims=True)
TX = Z["text"].astype(np.float32); TX /= np.linalg.norm(TX, axis=1, keepdims=True)
y = Z["y"]; cam = Z["cams"].astype(str); CAMS = list(dict.fromkeys(cam)); K = len(Z["labels"])
W_TEXT = 5.0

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

def decide(policy, c, t, D, idx):
    ii = idx(c, t); tr = train_idx(c, t, idx); C = build(tr)
    pd, pc = (F[ii] @ D.T).argmax(1), (F[ii] @ C.T).argmax(1); dis = pd != pc
    aD, aC = float((pd == y[ii]).mean()), float((pc == y[ii]).mean())
    if policy == "always": return True, aD, aC, C
    prev = idx(c, t - 1)
    okD = (F[prev] @ D.T).argmax(1) == y[prev]
    okC = np.array([(F[j] @ build(tr, drop=j).T).argmax() == y[j] for j in prev])
    if policy == "global_noloo":
        okCin = (F[prev] @ C.T).argmax(1) == y[prev]
        return okCin.mean() > okD.mean(), aD, aC, C
    if policy == "global":
        return okC.mean() > okD.mean(), aD, aC, C
    nb_n = int(policy.split("nb")[1]) if "_nb" in policy else 10
    targets = np.arange(len(ii)) if policy == "all_votes" else np.where(dis)[0]
    votes = 0.0
    for k in targets:
        nb = np.argsort(-(F[prev] @ F[ii[k]]))[:nb_n]
        votes += np.sign(okC[nb].mean() - okD[nb].mean())
    return votes > 0, aD, aC, C

def run(policy, T):
    idx = setup(T); out = []
    for c in CAMS:
        D = TX.copy(); accs = []
        for t in range(1, T):
            a, aD, aC, C = decide(policy, c, t, D, idx)
            accs.append(aC if a else aD)
            if a: D = C
        out.append(float(np.mean(accs)))
    return out

POLICIES = sys.argv[4].split(",") if len(sys.argv) > 4 else ["always", "yours", "global", "all_votes", "yours_nb5", "yours_nb20", "yours_nb40", "global_noloo"]
res = {p: {} for p in POLICIES}
for T in (4, 6, 10, 15):
    for p in POLICIES:
        res[p][str(T)] = run(p, T)
    print(MODE, "T", T, {p: round(np.mean(res[p][str(T)]) * 100, 2) for p in POLICIES}, flush=True)
json.dump(res, open(OUT, "w"))
