# 事前に決めたこと / Preregistration

答え合わせ用のカメラ34台の特徴量を作る**前に**、判定方法とコードを固定した。
The evaluation rule and the code were fixed **before** features for the 34 held-out cameras were extracted.

## 原文 / Original (2026-12-16 21:59 JST)

```
コード: adapt_bio_frozen.py (sha256先頭 e10e037baef38691)。パラメータ: TEMP=50, NB=10, W_TEXT=5。変更しない。
本番: 未使用カメラのうち300枚以上の10台 ['130', '75', '51', '28', '107', '117', '6', '108', '67', '98']、1台300枚(時間順に等間隔)。
追加: 150〜299枚の24台 ['90', '40', '66', '93', '36', '87', '44', '58', '10', '14', '137', '135', '24', '29', '126', '134', '64', '84', '13', '18', '81', '86', '53', '42']、1台150枚。
主な判定: recent(直前の期間だけで学び直す)設定で、カメラごとに T=4,6,10,15 の(君の作戦−いつも学び直す)の使ったAIの平均正解率の差を平均し、勝ち/負けの台数で符号検定(両側)。本番10台と追加24台を合わせた34台で判定し、10台だけ・24台だけの結果も並べて報告。
それ以外(cum設定、判断の正解率、自信の作戦など)もすべて報告する。
```

`src/adapt_or_skip.py` は、この `adapt_bio_frozen.py` をファイル名だけ変えたもの（中身は1文字も変えていない）。
`src/adapt_or_skip.py` is `adapt_bio_frozen.py` renamed, byte for byte:

```
sha256  e10e037baef38691b0f0eed2606a86853d7fbb01e2f3722794acddbe4fdcfd05
```

## English translation

- **Code:** `adapt_bio_frozen.py` (sha256 prefix `e10e037baef38691`). Parameters `TEMP=50`, `NB=10`, `W_TEXT=5`. Not to be changed.
- **Primary set:** the 10 unused cameras with ≥300 images: `130, 75, 51, 28, 107, 117, 6, 108, 67, 98`, 300 images each (evenly spaced in time).
- **Secondary set:** the 24 unused cameras with 150–299 images: `90, 40, 66, 93, 36, 87, 44, 58, 10, 14, 137, 135, 24, 29, 126, 134, 64, 84, 13, 18, 81, 86, 53, 42`, 150 images each.
- **Main test:** in the `recent` setting (the candidate is built only from the previous period), take for each camera the accuracy difference (ours − always adapt) averaged over T = 4, 6, 10, 15 periods, and run a two-sided sign test on the number of cameras that improved vs. got worse. Judged on all 34 cameras together; the 10-camera and 24-camera results are reported alongside.
- **Everything else** (the `cum` setting, decision accuracy, the confidence-based strategy, …) is reported too.

## 結果 / Outcome

| | 34台 / all 34 | 本番10台 / primary 10 | 追加24台 / secondary 24 |
|---|---|---|---|
| 平均の差 / mean gain | **+1.69 pt** | +0.82 pt | +2.06 pt |
| 良くなった / 悪くなった | 22 / 12 | 6 / 4 | 16 / 8 |
| 符号検定 / sign test | p = 0.12 | | |

方向は事前の予想どおりだったが、符号検定は p = 0.12 で、よく使われる基準（p < 0.05）には届かなかった。
The direction matched the prediction, but the sign test (p = 0.12) did not reach the usual p < 0.05 threshold.
