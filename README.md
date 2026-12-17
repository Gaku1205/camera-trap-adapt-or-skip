# 動物カメラAIは「学び直す」べきか？ / Adapt or Skip for Camera-Trap AI

**日本語** · [English](#english)

![結果](figures/result_ja.png)

## 一言で言うと

野生動物を撮る自動カメラのAIを、カメラごとに**学び直すか、今のまま使うか**を自動で決める方法を作った。
新しいAIと今のAIの**意見が割れた写真だけ**を見て、**似た写真で最近どっちが当たっていたか**で決める。
事前に決めたルールで、まだ一度も使っていないカメラで試したところ、

- **アメリカの34台**：「いつも学び直す」より平均 **+1.7 ポイント**（22台で改善、12台で悪化）。事前に決めた検定には、あと一歩届かなかった。
- **ニュージーランドの150台**（コードは1文字も変えずに）：平均 **+1.0 ポイント**（93台で改善、48台で悪化）。事前に決めた検定（p < 0.05）を**クリア**（p = 0.0002）。

ただし、学び直しがほぼ安全な場面では逆効果になる（下の「正直なところ」）。

![カメラの写真の例](figures/samples_ja.jpg)

*実際のカメラの写真（Caltech Camera Traps）。夜の白黒写真が多く、動物が小さかったり半分しか写っていなかったりする。*

## 思いついたきっかけ

応用情報技術者試験の勉強で、友達と答えが割れたとき、どっちを信じるか。自分は「最近、似た問題で自分が合ってたか」「印象に残っている問題か」で決めていた。
AIにも同じことをさせたらどうなるか、と思ったのが始まり。新しく学び直したAIと今のAIを「友達どうし」に見立てて、意見が割れたときだけ、似た問題での最近の成績で決める。

## なぜこれが問題なのか

森に置いたカメラは、季節が変わると背景も、写る動物の種類も変わっていく。
そこで「最近の写真で学び直せばいい」と思いがちだけど、**学び直すと逆に悪くなる**ことがある。2026年の大規模な研究（546台のカメラ）でも、素直な学び直しが、何も学ばないAIより悪くなる場合があると報告され、**いつ学び直すべきかを見分けること**は未解決の問題として挙げられている（Jeon et al., arXiv:2603.20509）。

たとえると、バイト先が変わったときに「前の店のやり方」をそのまま持ち込むか、「新しい店のやり方」に切り替えるか、という判断に近い。新しいやり方を覚えたつもりでも、たまたま見た数日分だけで覚えると、かえってミスが増えることがある。

## 方法：似た写真の最近の実績で決める

```mermaid
flowchart LR
    A[新しい期間の写真] --> B{今のAIと<br/>学び直したAIの<br/>意見が割れた?}
    B -- 割れてない --> Z[どっちでも同じ]
    B -- 割れた --> C[前の期間から<br/>似た写真を10枚探す]
    C --> D{その10枚で<br/>当たってたのは?}
    D -- 学び直したAI --> E[+1票]
    D -- 今のAI --> F[-1票]
    E --> G{票の合計が<br/>プラス?}
    F --> G
    G -- はい --> H[学び直す]
    G -- いいえ --> I[今のまま]
```

ポイントは2つ。

1. **意見が割れた写真だけを見る。** 2つのAIが同じ答えを出す写真は、どっちを選んでも結果が変わらないので無視していい。
2. **全体の成績ではなく、「似た写真」での成績を見る。** たとえば「夜のアライグマ」で迷っているなら、最近の夜の写真でどっちが強かったかを見る。

判断に使うのは**前の期間の正解ラベルだけ**で、これから判定する期間の正解は使わない。だから実際の運用でもそのまま使える。

### 実験の設定

| 項目 | 内容 |
|---|---|
| データ | [Caltech Camera Traps](https://lila.science/datasets/caltech-camera-traps)（アメリカ南西部、17種類） |
| もとのAI | [BioCLIP 2](https://huggingface.co/imageomics/bioclip-2)。動物の名前だけで当てる（学び直す前の正解率 約56〜58%） |
| 学び直し | そのカメラの正解つき写真から、動物ごとの「見本」（画像の特徴の平均）を作って足す |
| 期間 | 各カメラの写真を時間順に 4・6・10・15 個の期間に区切り、期間ごとに判断する |
| recent 設定 | 直前の期間だけで学び直す。**学び直しが危ない**設定 |
| cum 設定 | 過去の全期間で学び直す。**学び直しがほぼ安全**な設定 |
| 開発用 | カメラ30台（方法を考えるのに使った） |
| 答え合わせ用 | **一度も使っていない**カメラ34台。判定ルールとコードを先に固定してから実行（[事前に決めたこと](PREREGISTRATION.md)） |

## 1回目：アメリカの34台（答え合わせ用、recent 設定）

使ったAIの平均正解率（4通りの区切り方の平均）：

| 方法 | 正解率 | 「いつも学び直す」との差 | 良くなった / 悪くなった台数 |
|---|---|---|---|
| いつも見送る | 58.2% | | |
| AIの自信が低ければ学び直す | 62.8% | −7.15 pt | 9 / 25 |
| 見慣れない写真なら学び直す | 64.8% | −5.20 pt | 10 / 24 |
| いつも学び直す | 70.0% | 0 | |
| **似た写真の最近の実績で決める（今回）** | **71.7%** | **+1.69 pt**（95%の幅 +0.84〜+2.66） | **22 / 12** |
| 正解を知っている場合（理想） | 76.5% | +6.5 pt | |

- よく使われる「AIの自信」や「見慣れなさ」で決める方法は、学び直しが危ない場面ではむしろ大きく悪くなった。これは先行研究の報告とも合う。
- 今回の方法は、理想との差 6.5 ポイントのうち、約4分の1を埋めた。
- 開発用の30台でも同じ向き（+0.96 pt、20台で改善・10台で悪化）だった。

## 2回目：ニュージーランドの150台（事前登録した検証）

アメリカのデータだけでは「たまたま」の可能性があるので、国も動物もカメラもちがう **Wellington Camera Traps**（ニュージーランド、150台・22,500枚）で、同じコードを1文字も変えずに試した。写真の特徴を作る前に、写真の選び方と合格ラインを固定してある（[事前に決めたこと・2回目](PREREGISTRATION_WELLINGTON.md)）。

![ニュージーランドの結果](figures/result_wellington_ja.png)

| 方法（recent 設定） | 正解率 | 「いつも学び直す」との差 | 良くなった / 悪くなった台数 |
|---|---|---|---|
| いつも見送る | 46.8% | | |
| AIの自信が低ければ学び直す | 80.9% | −3.74 pt | 42 / 98 |
| 見慣れない写真なら学び直す | 82.4% | −2.16 pt | 46 / 92 |
| いつも学び直す | 84.6% | 0 | |
| **似た写真の最近の実績で決める（今回）** | **85.6%** | **+0.97 pt**（95%の幅 +0.66〜+1.30） | **93 / 48**（同じ 9台） |
| 正解を知っている場合（理想） | 87.4% | +2.8 pt | |

- **事前に決めた判定**：符号検定 p = 0.0002 で、合格ライン（p < 0.05）をクリア。
- 理想との差 2.8 ポイントのうち、約3分の1を埋めた。
- 1回目の34台と合わせた184台でも、115台で改善・60台で悪化（p = 0.00004）。
- 「自信」や「見慣れなさ」で決める方法は、ここでもはっきり悪くなった。

## 正直なところ（限界）

- **1回目（アメリカ34台）は、事前に決めた検定に届かなかった**（p = 0.12）。2回目（ニュージーランド150台）でクリアしたので、効果はあると考えているが、データは2つだけ。
- **学び直しが安全な設定（cum）では逆効果。** 過去の全期間で学び直すと、学び直しはほとんど失敗しない。そこでは今回の方法がたまに「見送る」を選ぶぶん損をする。アメリカ34台で −0.19 pt（11台で改善・23台で悪化）、ニュージーランド150台で **−0.85 pt（23台で改善・116台で悪化）**。**この方法は、学び直しで悪くなりやすい場面（直前の少ない写真だけで学び直す場合など）専用**と考えたほうがいい。
- **効果は小さい。** 平均で+1〜1.7ポイント。理想（正解を知っている場合）との差はまだ大きい。
- **学び直しは簡易版。** AIの中身を本格的に再学習したわけではなく、「見本」を足す軽い方法で試した。
- **アイデアの部品は既にある。** 「近くの似たデータでの成績で、使うAIを選ぶ」考え方は古くからある（dynamic classifier selection、Woods et al., 1997）。2つのモデルの不一致を使って性能の低下に気づく研究もある。今回の新しさは、それを**動物カメラの「学び直すか見送るか」の判断**に当てはめて、事前に決めたルールで確かめた点。
- データは1つ（アメリカ南西部）だけ。

## 動かし方

GPUはいらない。保存してある特徴量から、全部の実験をやり直せる（ノートPCで数分）。

```bash
pip install -r requirements.txt
./reproduce.sh          # 実験をやり直して、results/ と figures/ を作り直す
python src/analyze.py   # 数字とグラフだけ作り直す
```

特徴量そのものを作り直したいときは、`notebooks/` のノートブックを Google Colab（T4 GPU）で開いて「すべてのセルを実行」する。

## ファイル

```
src/adapt_or_skip.py      実験の本体（事前に固定したコードそのまま）
src/analyze.py            数字の集計とグラフ
src/select_wellington.py  ニュージーランドのデータから写真を選ぶ
data/bioclip_dev30.npz    開発用30台の特徴量（9,000枚）
data/bioclip_holdout34.npz 答え合わせ用34台の特徴量（6,600枚）
data/holdout_cameras.json 答え合わせ用カメラの一覧
data/bioclip_wellington150.npz ニュージーランド150台の特徴量（22,500枚）
data/wellington_cameras.json   ニュージーランドで使ったカメラの一覧
results/                  実験結果（JSON）
figures/                  グラフ
notebooks/                特徴量を作るノートブック（Colab用）
PREREGISTRATION.md        事前に決めたこと（1回目・アメリカ）
PREREGISTRATION_WELLINGTON.md  事前に決めたこと（2回目・ニュージーランド）
```

## 作り方について

アイデア出しと方向の判断は自分（Gaku1205）、実験コードの作成には AI（Claude）を使った。コードと数字は自分でも読んで確かめている。

## クレジット

- データ：Caltech Camera Traps（Beery, Van Horn & Perona, "Recognition in Terra Incognita", ECCV 2018）。[LILA BC](https://lila.science/datasets/caltech-camera-traps) で公開。利用条件は LILA BC の記載に従う。このリポジトリには、説明用の写真6枚と、BioCLIP 2 で作った特徴量だけを置いている。
- データ（2回目）：Wellington Camera Traps（Anton, Hartley, Geldenhuis & Wittmer, "Monitoring the mammalian fauna of urban areas using remote cameras and citizen science", Journal of Urban Ecology, 2018）。[LILA BC](https://lila.science/datasets/wellingtoncameratraps) で公開。
- 写真のデータのライセンスはどちらも Community Data License Agreement（Permissive 1.0）。
- モデル：[BioCLIP 2](https://huggingface.co/imageomics/bioclip-2)（Imageomics Institute）
- 問題設定：Jeon et al., "Lessons and Open Questions from a Unified Study of Camera-Trap Species Recognition Over Time", arXiv:2603.20509

コードは MIT License。

---

<a id="english"></a>

# English

![Result](figures/result_en.png)

## In one sentence

When should a camera-trap AI be updated with a camera's own recent photos, and when should the update be skipped? This repo decides by looking only at photos where the current and the updated model **disagree**, and checking **which model was right on similar recent photos**. With the rule fixed in advance and tested on cameras never used during development:

- **34 cameras in the USA:** **+1.7 points** over always-adapting on average (22 better, 12 worse); the preregistered sign test narrowly missed (p = 0.12).
- **150 cameras in New Zealand**, same unchanged code: **+1.0 point** (93 better, 48 worse); the preregistered sign test **passed** (p = 0.0002).

It backfires when adaptation is already safe (see Limitations).

![Sample photos](figures/samples_en.jpg)

*Real camera-trap photos (Caltech Camera Traps): mostly night-time infrared shots, often with small or partly visible animals.*

## Where the idea came from

While studying for an IT certification exam, when a friend and I disagreed on an answer, I decided whom to trust by asking: was I right on similar questions recently? This project gives the same rule to two AI models that disagree.

## Why it matters

At a fixed site, backgrounds and species mix drift over time. Updating a model with recent data sounds safe, but it can make things worse: a 2026 study over 546 camera traps reports that naive adaptation can fall below zero-shot performance, and lists knowing *when* an update is needed as an open question (Jeon et al., arXiv:2603.20509).

## Method: local track record

For each new period of a camera's stream:

1. Build the candidate (updated) model from the camera's labeled photos of past periods.
2. For every new photo where the current and candidate models disagree, find the 10 most similar photos from the previous period and compare how often each model was right on them (the candidate is scored leave-one-out). Vote +1 for the candidate or −1 for the current model.
3. Adapt if the votes sum to more than zero; otherwise keep the current model.

Only labels from the *previous* period are used, so the rule can run in deployment.

### Setup

- Data: [Caltech Camera Traps](https://lila.science/datasets/caltech-camera-traps), 17 classes.
- Base model: [BioCLIP 2](https://huggingface.co/imageomics/bioclip-2), zero-shot from class names (≈56–58% accuracy).
- Update: add per-class prototypes (mean image features) from the camera's labeled photos to the text embeddings.
- Each camera's stream is split into 4, 6, 10 or 15 chronological periods.
- `recent`: the candidate uses only the previous period (adaptation is risky). `cum`: it uses all past periods (adaptation is mostly safe).
- 30 development cameras; **34 held-out cameras** evaluated once with code and test fixed beforehand ([Preregistration](PREREGISTRATION.md)).

## Round 1: 34 held-out cameras in the USA (`recent`)

| Strategy | Accuracy | vs. always adapt | Cameras better / worse |
|---|---|---|---|
| Never adapt | 58.2% | | |
| Adapt when confidence is low | 62.8% | −7.15 pt | 9 / 25 |
| Adapt when input looks unusual | 64.8% | −5.20 pt | 10 / 24 |
| Always adapt | 70.0% | 0 | |
| **Local track record (ours)** | **71.7%** | **+1.69 pt** (95% CI +0.84 to +2.66) | **22 / 12** |
| Oracle | 76.5% | +6.5 pt | |

Confidence- and novelty-based triggers hurt badly when adaptation is risky, in line with prior reports. Ours closes about a quarter of the gap to the oracle. The development cameras point the same way (+0.96 pt, 20 better / 10 worse).

## Round 2: 150 cameras in New Zealand (preregistered)

The same, unchanged code was run on **Wellington Camera Traps** (New Zealand; 150 cameras, 22,500 images), with selection and success criterion fixed before feature extraction ([Preregistration 2](PREREGISTRATION_WELLINGTON.md)).

![New Zealand result](figures/result_wellington_en.png)

| Strategy (`recent`) | Accuracy | vs. always adapt | Cameras better / worse |
|---|---|---|---|
| Never adapt | 46.8% | | |
| Adapt when confidence is low | 80.9% | −3.74 pt | 42 / 98 |
| Adapt when input looks unusual | 82.4% | −2.16 pt | 46 / 92 |
| Always adapt | 84.6% | 0 | |
| **Local track record (ours)** | **85.6%** | **+0.97 pt** (95% CI +0.66 to +1.30) | **93 / 48** (9 ties) |
| Oracle | 87.4% | +2.8 pt | |

The preregistered sign test passed (p = 0.0002 < 0.05). Pooled with the 34 round-1 cameras: 115 better, 60 worse (p = 0.00004).

## Limitations

- **Round 1 (34 US cameras) missed its preregistered test** (p = 0.12); round 2 (150 NZ cameras) passed it. Still, only two datasets.
- **It backfires when adaptation is safe** (`cum`, training on all past periods): −0.19 pt in the USA (11 better / 23 worse) and **−0.85 pt in New Zealand (23 better / 116 worse)**. Use it only where adaptation is risky, e.g. when updating from a small recent window.
- **The effect is small**: +1 to +1.7 points on average.
- The update is a lightweight prototype update, not full fine-tuning.
- The building blocks are known: selecting a model by its accuracy on nearby samples is classic dynamic classifier selection (Woods et al., 1997), and model disagreement has been used to detect performance drops. The contribution here is applying it to the adapt-or-skip decision for camera traps and testing it with a fixed, preregistered rule.
- One dataset (southwestern US).

## Reproduce

No GPU needed; everything reruns from the saved features in a few minutes.

```bash
pip install -r requirements.txt
./reproduce.sh
```

To rebuild the features, open the notebooks in `notebooks/` on Google Colab (T4 GPU) and run all cells.

## How this was made

Ideas and direction by Gaku1205; the experiment code was written with an AI assistant (Claude) and checked by hand.

## Credits

- Data: Caltech Camera Traps (Beery, Van Horn & Perona, "Recognition in Terra Incognita", ECCV 2018), hosted by [LILA BC](https://lila.science/datasets/caltech-camera-traps); see LILA BC for terms of use. This repo includes only six example photos and derived BioCLIP 2 features.
- Data (round 2): Wellington Camera Traps (Anton, Hartley, Geldenhuis & Wittmer, Journal of Urban Ecology, 2018), hosted by [LILA BC](https://lila.science/datasets/wellingtoncameratraps).
- Both image datasets are released under the Community Data License Agreement (Permissive 1.0).
- Model: [BioCLIP 2](https://huggingface.co/imageomics/bioclip-2) (Imageomics Institute).
- Problem framing: Jeon et al., arXiv:2603.20509.

Code released under the MIT License.
