# 内容の追加方法

記事やページを増やすときの手順です。環境づくりは [SETUP.md](SETUP.md)、書式(注記ボックスなど)は [README.md](README.md) を参照してください。
コマンドはリポジトリのフォルダで実行します。

## 基本の流れ

1. `hugo server -D` を起動して http://localhost:1313/ を開く。
2. ファイルを追加して書く。
3. 公開するときに `draft: true` を `false` にする。
4. コミットして `staging` で確認し、`main` に push する([SETUP.md の「公開する」](SETUP.md#5-公開する))。

新しいフォルダを作ったのにプレビューに出ない(404 になる)ときは、`Ctrl+C` で `hugo server` を止めて起動し直します。

ファイル名とフォルダ名はそのまま URL になるので、半角の英小文字・数字・ハイフンで付けます。
`date` が未来のページと `draft: true` のページは、公開版には出ません。

| 追加するもの | 置き場所 | サイドバー |
|---|---|---|
| ノート(1 本で完結する記事) | `content/notes/<分類>/` | 分類名だけが並ぶ |
| ノートの分類 | `content/notes/<分類>/_index.md` | 自動で追加 |
| 講義と章 | `content/lectures/<講義名>/` | 自動で追加 |
| ツール/小物 | `content/tools/<ツール名>/` | 自動で追加 |
| 固定ページ | `content/<名前>.md` | `hugo.toml` に書いたときだけ |
| お知らせ | `content/_index.md` | — |
| リンク | `content/links.md` | — |

## ノート

```powershell
hugo new notes/math/fourier-series.md
```

作られたファイルの front matter を埋めます。

```yaml
---
title: "フーリエ級数"
date: 2026-11-29T11:00:00+09:00
draft: true
summary: "周期関数を三角関数の和で表す。"   # 一覧に出る説明
tags: ["フーリエ解析"]                     # 新しいタグは自動で作られる
---
```

- 本文の見出しは `##` から始めます。見出しがあると目次が付きます(`toc: false` で消せます)。
- 数式は `$...$` と `$$...$$` です。本文でドル記号そのものを書くときは、表示が崩れていないか確認してください。
- 更新日を出すときは `lastmod: 2026-12-10` を足します。
- 前後のノートへのリンクは、同じ分類の中で日付順に付きます。

### 図やファイルを付ける

ノートを「フォルダ + `index.md`」の形で作り、図を同じフォルダに置きます。

```powershell
hugo new notes/math/fourier-series/index.md
```

```text
content/notes/math/fourier-series/index.md
content/notes/math/fourier-series/square-wave.png
```

```markdown
![方形波の部分和](square-wave.png)

[データをダウンロード](data.csv)
```

### グラフを画面で直す

Python のスクリプトで描いた図は、操作画面で軸の範囲、軸の名前、凡例の位置、線の太さなどを直せます
(Python と numpy、matplotlib が必要です)。リポジトリのフォルダで実行します。

```powershell
python tools/figedit.py content/notes/numerical/pico2-heat-diffusion/analyze_heat.py
```

- 値を書き換えると、少し待つか Enter キーで図が描き直されます。見えている図が保存される図です。
- 「保存」(`Ctrl+S`)で、`figures/` の PNG と設定 `figures/settings.json` を書き換えます。ページのプレビューは再読み込みで反映されます。
- 次に `analyze_heat.py` を実行しても、保存した設定が使われます。両方のファイルをコミットします。
- 図の体裁は、色覚の違いがあっても区別できる配色、線種か記号の併用、四辺の枠、内向きの目盛り、図の中の文字は英語、にしています。

新しい図のスクリプトをこの画面で使うには、`DEFAULTS`、`load_settings()`、`draw()`、`save()`、`SETTINGS` を用意します
([analyze_heat.py](content/notes/numerical/pico2-heat-diffusion/analyze_heat.py) が例)。

### 他のページへのリンク

`/staging/` でも正しく動くように、`relref` で書きます。

```markdown
[pn 接合のノート]({{< relref "/notes/semiconductor/pn-junction-built-in-potential" >}})
```

リンク先がないとビルドが失敗します。下書きへのリンクも公開版のビルドでは失敗するので、リンク先を先に公開します。

## ノートの分類

フォルダと `_index.md` を作ります(`content/notes/electronics/_index.md` の例)。

```yaml
---
title: "電子回路"
eyebrow: "Electronics"   # 見出しの上の英語名
weight: 7                # 並び順(小さいほど上)
---
```

今の並び順は、数学 1・物理 2・半導体 3・数値計算 4・計算機工学 5・その他 6 です。
分類の中にさらにフォルダと `_index.md` を作ると、小分類になります。

## 講義ノート

先に講義のフォルダと `_index.md` を手で作ります(`content/lectures/semiconductor-physics/_index.md` の例)。

```yaml
---
title: "半導体物理"
eyebrow: "Semiconductor physics"
summary: "結晶構造からデバイスの基礎まで。"   # 講義の一覧に出る説明
weight: 1                                    # 講義の並び順
---
```

次に章を作ります。

```powershell
hugo new lectures/semiconductor-physics/01-crystal.md
```

- `weight` は章を作るたびに 1 になっているので、章の番号に書き換えます。
- 「第 n 章」は `weight` の順に自動で付きます。公開版では下書きの章を飛ばして数えるので、前の章から順に公開します。
- 公開する章は `draft: false` にします。

## ツール/小物

`content/tools/<ツール名>/` を作り、`index.md` と `tool.js` を手で書きます(`hugo new` は使いません)。
同じフォルダの `.js` はすべて自動で読み込まれます。

`content/tools/ohm/index.md` の例:

```markdown
---
title: "オームの法則の計算機"
date: 2026-11-29
draft: true
summary: "電圧と抵抗から電流を計算する。"
weight: 3
tags: ["回路"]
---

$I = V / R$ を計算します。

<div class="tool-panel" id="ohm-tool">
  <form class="tool-form" autocomplete="off">
    <label><span>電圧 V [V]</span><input name="v" value="5" inputmode="decimal"></label>
    <label><span>抵抗 R [Ω]</span><input name="r" value="1000" inputmode="decimal"></label>
  </form>
  <div class="tool-result" aria-live="polite">
    <table>
      <tbody>
        <tr><th>電流 I</th><td data-out="i">–</td></tr>
      </tbody>
    </table>
  </div>
</div>
```

`content/tools/ohm/tool.js` の例:

```js
(function () {
  var root = document.getElementById("ohm-tool");
  if (!root) return;
  var form = root.querySelector("form");

  function calc() {
    var v = Number(form.elements.v.value);
    var r = Number(form.elements.r.value);
    root.querySelector('[data-out="i"]').textContent =
      r > 0 && isFinite(v) ? (v / r).toPrecision(3) + " A" : "–";
  }

  form.addEventListener("input", calc);
  form.addEventListener("submit", function (e) { e.preventDefault(); });
  calc();
})();
```

- HTML のブロックの中には空行を入れないでください(途中から Markdown として解釈されます)。
- ダウンロード用の `.js` を置きたいときは、自動で読み込まれないように別の拡張子(`.js.txt` など)にします。
- 入力欄のあるツールの実例は [content/tools/pn-junction/](content/tools/pn-junction/)、記事とファイル配布の例は [content/tools/scientific-plotting/](content/tools/scientific-plotting/) です。

## 固定ページ

`content/about.md` を手で作ります。

```yaml
---
title: "このサイトについて"
draft: true
math: false      # 数式を使うなら true
---
```

メニューに出すときは `hugo.toml` に足します。

```toml
[[menu.main]]
  identifier = "about"
  name = "このサイトについて"
  url = "/about/"
  weight = 20
```

## お知らせ

[content/_index.md](content/_index.md) の `news` の先頭に足します。

```yaml
news:                      # お知らせ(新しいものを上に)
  - date: "2026-12-01"
    text: "講義ノートを追加しました。"
```

## リンク

[content/links.md](content/links.md) の `groups` に足します。新しいグループは `title` と `items` を持つ項目を追加します。

```yaml
  - title: "参考サイト"
    en: "References"
    items:
      - name: "Hugo"
        url: "https://gohugo.io/"
        note: "このサイトのビルドに使っています。"
```
