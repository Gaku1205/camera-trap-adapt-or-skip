"""Summarize results and draw the figures.

Usage (from the repository root):
    python src/analyze.py

Reads  results/{dev30,holdout34,wellington150}_{recent,cum}.json
Writes figures/result_{ja,en}.png (USA held-out), figures/result_wellington_{ja,en}.png (New Zealand)
and prints the numbers used in README.md.
"""
import json
from math import comb
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"
FIG = ROOT / "figures"

# Method names as stored by src/adapt_or_skip.py (Japanese keys) -> English
KEYS = {
    "君の作戦": "Local track record (ours)",
    "自信が低いと学び直す": "Adapt when confidence is low",
    "いつもと違うと学び直す": "Adapt when input looks unusual",
    "いつも学び直す": "Always adapt",
    "いつも見送る": "Never adapt",
    "ランダム": "Random",
    "正解を知ってる場合": "Oracle",
}


def per_camera_gain(res, name, base="いつも学び直す"):
    """Accuracy gain over always-adapt per camera, averaged over the 4 period lengths (points)."""
    return np.mean(
        [np.array(res[T][name]["percam"]) - np.array(res[T][base]["percam"]) for T in res], axis=0
    ) * 100


def sign_test(d):
    w, l = int((d > 0).sum()), int((d < 0).sum())
    n, k = w + l, min(w, l)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)
    return w, l, p


def boot_ci(d, n=10000, seed=0):
    rng = np.random.default_rng(seed)
    bs = [rng.choice(d, len(d)).mean() for _ in range(n)]
    return np.percentile(bs, [2.5, 97.5])


def report():
    out = {}
    for split in ("dev30", "holdout34", "wellington150"):
        for mode in ("recent", "cum"):
            res = json.load(open(RES / f"{split}_{mode}.json"))
            print(f"\n=== {split} / {mode} ===")
            for T, r in res.items():
                row = "  ".join(f"{KEYS[k].split(' (')[0]}: {v['acc'] * 100:.1f}" for k, v in r.items())
                print(f"  periods={T:>2}  {row}")
            for name in ("君の作戦", "自信が低いと学び直す", "いつもと違うと学び直す"):
                d = per_camera_gain(res, name)
                w, l, p = sign_test(d)
                lo, hi = boot_ci(d)
                print(f"  {KEYS[name]:32s} gain {d.mean():+.2f} pt  95% CI [{lo:+.2f}, {hi:+.2f}]  "
                      f"better {w} / worse {l}  sign test p={p:.2g}")
                out[(split, mode, name)] = d
    return out


def draw(gains, lang, split="holdout34"):
    for f in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
              "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"):
        if Path(f).exists():
            fm.fontManager.addfont(f)
    plt.rcParams["font.family"] = "Noto Sans CJK JP"
    ink, ink2, grid = "#191919", "#666666", "#e6e6e6"
    BLUE, ORANGE, AQUA, RED = "#257de0", "#f47230", "#00b894", "#ec4647"
    ja = lang == "ja"

    methods = [
        ("君の作戦", BLUE, "似た写真の最近の実績で決める（今回の方法）" if ja else "Local track record (ours)"),
        ("いつもと違うと学び直す", AQUA, "見慣れない写真なら学び直す" if ja else "Adapt when input looks unusual"),
        ("自信が低いと学び直す", ORANGE, "AIの自信が低ければ学び直す" if ja else "Adapt when confidence is low"),
    ]

    fig = plt.figure(figsize=(11, 5.6), dpi=170)
    axA = fig.add_axes([0.06, 0.17, 0.36, 0.58])
    axB = fig.add_axes([0.53, 0.17, 0.45, 0.58])

    # Panel A: mean gain with 95% CI, held-out cameras, "recent" setting
    for i, (key, col, lab) in enumerate(methods):
        d = gains[(split, "recent", key)]
        lo, hi = boot_ci(d)
        y = len(methods) - 1 - i
        axA.plot([lo, hi], [y, y], color=col, lw=3, solid_capstyle="round", zorder=2)
        axA.plot(d.mean(), y, "o", color=col, ms=11, mec="white", mew=2, zorder=3)
        axA.text(-11.2, y + 0.33, lab, fontsize=9.5, color=ink, va="center")
        axA.text(hi + 0.4 if d.mean() > 0 else lo - 0.4, y, f"{d.mean():+.1f}",
                 fontsize=9.5, color=ink, va="center", ha="left" if d.mean() > 0 else "right",
                 fontweight="bold")
    axA.axvline(0, color=ink2, lw=1)
    axA.set_xlim(-11.5, 4.5)
    axA.set_ylim(-0.6, len(methods) - 0.2)
    axA.set_yticks([])
    axA.set_xlabel("「いつも学び直す」との正解率の差（ポイント）" if ja else "Accuracy vs. always adapting (points)",
                   fontsize=9, color=ink2)
    axA.set_title("A  方法ごとの平均（点）と95%の幅（線）" if ja else "A  Mean (dot) and 95% interval (line)",
                  fontsize=10.5, color=ink, loc="left", pad=10)

    # Panel B: per-camera gain of our method, sorted
    d = np.sort(gains[(split, "recent", "君の作戦")])[::-1]
    w, l, p = sign_test(d)
    cols = [BLUE if v > 0 else RED if v < 0 else ink2 for v in d]
    axB.bar(range(len(d)), d, color=cols, width=0.78, edgecolor="white", linewidth=1)
    axB.axhline(0, color=ink2, lw=1)
    axB.set_xlim(-0.8, len(d) - 0.2)
    axB.set_xticks([])
    axB.set_ylabel("差（ポイント）" if ja else "Gain (points)", fontsize=9, color=ink2)
    axB.set_xlabel("カメラ（良くなった順）" if ja else "Camera (sorted)", fontsize=9, color=ink2)
    axB.set_title(("B  今回の方法：カメラ1台ずつの結果" if ja else "B  Our method, camera by camera"),
                  fontsize=10.5, color=ink, loc="left", pad=10)
    axB.text(w / 2 - 0.5, d.max() * 0.93, (f"良くなった {w}台" if ja else f"{w} better"),
             color=BLUE, fontsize=10, ha="center", fontweight="bold")
    axB.text(w + l / 2 - 0.5, d.min() * 0.93, (f"悪くなった {l}台" if ja else f"{l} worse"),
             color=RED, fontsize=10, ha="center", fontweight="bold")

    for ax in (axA, axB):
        ax.grid(axis="x" if ax is axA else "y", color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for s in ("top", "right", "left"):
            ax.spines[s].set_visible(False)
        ax.spines["bottom"].set_color(grid)
        ax.tick_params(colors=ink2, labelsize=8.5, length=0)

    TITLES = {
        ("holdout34", True): ("学び直すか見送るか：「似た写真の最近の実績」で決めると、まだ使っていない34台でも上回った",
                              "アメリカ（Caltech Camera Traps）・BioCLIP 2。直前の期間だけで学び直す設定。4通りの期間の区切り方の平均。限界はREADMEの「正直なところ」に記載"),
        ("holdout34", False): ("Adapt or skip: deciding by the local track record beat always-adapting on 34 unseen cameras",
                               "USA (Caltech Camera Traps), BioCLIP 2, 'recent' setting, averaged over 4 period lengths. See Limitations in the README."),
        ("wellington150", True): ("2回目：ニュージーランドの150台でも、同じコードのまま上回った（93台で改善・48台で悪化）",
                                  "Wellington Camera Traps・BioCLIP 2。事前に決めた判定（符号検定 p < 0.05）をクリア。直前の期間だけで学び直す設定"),
        ("wellington150", False): ("Round 2: the same, unchanged code also won on 150 cameras in New Zealand (93 better, 48 worse)",
                                   "Wellington Camera Traps, BioCLIP 2. Preregistered sign test passed (p < 0.05). 'recent' setting."),
    }
    t1, t2 = TITLES[(split, ja)]
    fig.text(0.06, 0.93, t1, fontsize=13, fontweight="bold", color=ink)
    fig.text(0.06, 0.875, t2, fontsize=9, color=ink2)
    FIG.mkdir(exist_ok=True)
    fig.savefig(FIG / (f"result_{lang}.png" if split == "holdout34" else f"result_{split.replace('150', '')}_{lang}.png"))
    plt.close(fig)


if __name__ == "__main__":
    g = report()
    for split in ("holdout34", "wellington150"):
        draw(g, "ja", split)
        draw(g, "en", split)
    print("\nfigures written to", FIG)
