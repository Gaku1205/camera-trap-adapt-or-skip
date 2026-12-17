# 事前に決めたこと（2回目：ニュージーランド） / Preregistration 2: Wellington, New Zealand

2026-12-17 09:33 JST。写真の特徴量を作る**前に**、以下を固定した。
Fixed on 2026-12-17 09:33 JST, **before** any image features were extracted for this dataset.

## 日本語

**目的**：1回目（アメリカ・Caltech Camera Traps）で見えた効果が、国も動物もちがう別のデータでも出るかを確かめる。

**データ**：Wellington Camera Traps（ニュージーランド・ウェリントン）。
- 写真の選び方は `src/select_wellington.py` のとおり（sha256 `e8bce0aec00cfc64…`）。
  - 1回の撮影（3枚連続）のうち最初の1枚だけを使う。
  - 正解が1種類だけの写真に限る。「空っぽ」と「判別不能」は除く。ネズミの細かい種類（ship rat, norway rat）は「rat」にまとめる。
  - 日時はファイル名から読む（データの日時欄は日と月の順番が混ざっているため）。
  - 使える写真が150枚以上ある**全カメラ（150台）**を使い、各カメラ150枚を時間順に等間隔で選ぶ（計22,500枚）。
  - 写真リストのsha256：`500281871ca8e2e4557cdca79ecb5b7f7669cf4c8d176d8dfe4858f4113601be`
  - ダウンロードに3回失敗した写真は除外し、その枚数を報告する。
- 1回目との違い：1回目は300枚以上のカメラは300枚使ったが、今回は全カメラ150枚にそろえる（写真の枚数を抑えるため）。

**もとのAI**：BioCLIP 2。動物の名前は、一般名と学名を使った3種類の文の平均（1回目と同じ形）。

**コード**：`src/adapt_or_skip.py`（1回目と同じファイル。sha256 `e10e037baef38691…`、パラメータ TEMP=50, NB=10, W_TEXT=5）。1文字も変えない。

**主な判定**（1回目と同じ）：recent 設定で、カメラごとに T=4, 6, 10, 15 での（今回の方法 − いつも学び直す）の正解率の差を平均し、良くなった台数と悪くなった台数で**符号検定（両側）**。**p < 0.05 で「効果あり」**とする。差がちょうど0のカメラは数えない。

**一緒に報告すること**：cum 設定の結果、ほかの方法（自信・見慣れなさ）の結果、平均の差の95%ブートストラップ区間、1回目の34台と合わせた184台での符号検定。結果が悪くても全部載せる。

## English

**Goal:** test whether the effect seen on Caltech Camera Traps (USA) also appears on a different country, species set and camera network.

**Data:** Wellington Camera Traps (New Zealand), selected by `src/select_wellington.py` (sha256 `e8bce0aec00cfc64…`): first frame of each 3-image sequence; images with exactly one label, excluding `empty` and `unclassifiable`; `ship rat` and `norway rat` merged into `rat`; timestamps parsed from file names (the metadata date field mixes day/month order); **all 150 cameras** with ≥150 usable images, 150 images per camera evenly spaced in time (22,500 images; list sha256 `500281871ca8e2e4…`). Images that fail to download after 3 attempts are dropped and the count is reported. Unlike round 1, every camera uses 150 images.

**Model:** BioCLIP 2, class text = mean of three prompts using common and scientific names (same form as round 1).

**Code:** `src/adapt_or_skip.py`, unchanged (sha256 `e10e037baef38691…`; TEMP=50, NB=10, W_TEXT=5).

**Main test** (same as round 1): in the `recent` setting, per camera, average over T = 4, 6, 10, 15 of the accuracy difference (ours − always adapt); two-sided **sign test** on cameras better vs. worse, ties excluded. **Success: p < 0.05.**

**Also reported:** the `cum` setting, the other strategies, a 95% bootstrap interval of the mean gain, and a sign test pooled with the 34 round-1 held-out cameras (184 cameras). Everything is reported regardless of outcome.

## 結果 / Outcome (2026-12-17)

写真は22,500枚すべてダウンロードでき（失敗0枚）、写真リストは事前に決めたもの（sha256 `500281871ca8e2e4…`）と順番まで一致した。何も学ばないAIの正解率は47.2%。
All 22,500 images downloaded (0 failures); the list matched the preregistered sha256 in order. Zero-shot accuracy: 47.2%.

| | recent（主な判定 / main test） | cum |
|---|---|---|
| 平均の差 / mean gain vs. always adapt | **+0.97 pt**（95% CI +0.66 〜 +1.30） | −0.85 pt（95% CI −1.01 〜 −0.69） |
| 良くなった / 悪くなった / 同じ | **93 / 48 / 9** | 23 / 116 / 11 |
| 符号検定 / sign test | **p = 0.0002**（合格 / passed） | p < 0.0001（悪化 / worse） |

1回目の34台と合わせた184台（recent）：115台で改善・60台で悪化、p = 0.00004。
Pooled with round 1 (184 cameras, `recent`): 115 better, 60 worse, p = 0.00004.

学び直しがほぼ安全な cum 設定では、はっきり悪くなった。
In the `cum` setting, where adaptation is mostly safe, the method clearly hurts.
