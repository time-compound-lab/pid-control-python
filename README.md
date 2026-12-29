# 『PID制御入門』のコード

Pythonで動かしてわかるゲイン調整　P・I・Dの効き方からジーグラ・ニコルス法、積分ワインドアップ、離散化まで

Time & Compound Lab の本『PID制御入門』（ディーン・クラウストン）に載っているコードの全部です。

## 手に入れ方

- 緑の「Code」ボタン →「Download ZIP」で、まとめて手に入ります。
- git を使うなら：`git clone https://github.com/time-compound-lab/pid-control-python.git`

## 動かし方

必要なもの：Python 3.12 以上（本文のコードは標準ライブラリだけ）。グラフを出すときは matplotlib、cross_check.py には control と simple-pid、check_c.py には C コンパイラ

例：

```
python3 ch01.py
python3 answers/ans01.py
```

## フォルダ

`pid.py` は少しずつ書き足していく道具箱の完成形。`ch01.py`〜`ch14.py` は章ごとのコードで、どれも `pid.py` と同じフォルダに置けば、その章だけで動きます（第14章は `mystery.py` も要ります。中身は、解き終えてから見てください）。`answers/` は付録A の演習の解答です。学ぶためのコードです。発熱するもの、高い電圧、動く機械を、このコードだけに任せないでください。

## 使ってよい範囲

MIT ライセンスです。自由に写し、直し、使ってください。
