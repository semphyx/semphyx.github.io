# ブログ執筆環境のセットアップ(Windows)

新しい PC で、このサイトを編集・プレビューできるようにする手順です(2026-11-29 に Windows 11 で構築)。
記事などの追加方法は [ADDING.md](ADDING.md)、書式は [README.md](README.md) を参照してください。コマンドは PowerShell で実行します。

## 必要なもの

| 道具 | 用途 | 備考 |
|---|---|---|
| Git | クローン、コミット、push | |
| Hugo Extended **0.159.0** | ビルドとプレビュー | 版は [.github/workflows/hugo.yml](.github/workflows/hugo.yml) の `HUGO_VERSION` に合わせる |
| GitHub CLI(任意) | GitHub へのログイン | |

テーマや npm のパッケージは使っていないので、Node.js や Ruby は要りません。
`content/tools/scientific-plotting/` の Python スクリプトを動かすときだけ Python が必要です(サイトのビルドには不要)。

## 1. 道具を入れる

```powershell
winget install --id Git.Git --exact
```

```powershell
winget install --id GitHub.cli --exact
```

```powershell
winget install --id Hugo.Hugo.Extended --exact --version 0.159.0
```

`winget upgrade --all` で Hugo の版が上がらないように固定します。

```powershell
winget pin add --id Hugo.Hugo.Extended --exact
```

入れたあとはターミナルを開き直し、版を確認します(`v0.159.0` と `+extended` が出れば正しい)。

```powershell
hugo version
```

## 2. クローンする

置きたいフォルダで実行します。

```powershell
git clone https://github.com/semphyx/semphyx.github.io
```

```powershell
cd semphyx.github.io
```

## 3. GitHub の設定

push するためにログインします。

```powershell
gh auth login
```

このリポジトリは公開されているので、コミットのメールアドレスには GitHub の noreply アドレスを使います
(GitHub の Settings → Emails に表示されます)。`<...>` を自分の値に置き換えてください。

```powershell
git config user.name "<名前>"
```

```powershell
git config user.email "<ID>+<ユーザー名>@users.noreply.github.com"
```

## 4. プレビューする

```powershell
hugo server -D
```

http://localhost:1313/ を開きます。`-D` は下書き(`draft: true`)も表示する指定です。
ファイルを保存すると表示が更新されます。終了は `Ctrl+C` です。

公開時と同じ条件で、ビルドが通るかだけを確かめるには次を実行します(出力先の `public/` は git の対象外)。

```powershell
hugo --gc --minify
```

## 5. 公開する

| push 先 | 公開される場所 |
|---|---|
| `staging` | https://semphyx.github.io/staging/ (確認用。URL を知っていれば誰でも見られる) |
| `main` | https://semphyx.github.io/ (本番) |

push すると GitHub Actions がビルドしてデプロイします。結果はリポジトリの Actions タブで確認できます。

## 補足:Claude Code デスクトップアプリでプレビューする

アプリで開くフォルダの `.claude/launch.json` に次を書くと、`blog` という名前でプレビューを起動できます。
`<ユーザー名>` は Windows のユーザー名に置き換えます。

```json
{
  "version": "0.0.1",
  "configurations": [
    {
      "name": "blog",
      "runtimeExecutable": "C:/Users/<ユーザー名>/AppData/Local/Microsoft/WinGet/Links/hugo.exe",
      "runtimeArgs": ["server", "--buildDrafts", "--port", "1313", "--bind", "127.0.0.1"],
      "port": 1313
    }
  ]
}
```

- 上の階層のフォルダから始めたセッションでは、そのフォルダの `.claude/launch.json` が読まれます。
  その場合はそちらに同じ項目を追加し、`runtimeArgs` に `"--source", "<クローンしたフォルダ>"` を足します。
- この設定は PC ごとの内容なので、コミットしないように除外します。

```powershell
Add-Content .git\info\exclude ".claude/" -Encoding ascii
```

## うまくいかないとき

| 症状 | 対処 |
|---|---|
| `hugo` が見つからない | ターミナル(アプリ)を開き直す |
| 書いた記事が公開されない | `draft: false` になっているか、`date` が未来になっていないかを確認する |
| ローカルと公開版で表示が違う | `hugo version` が `HUGO_VERSION` と同じかを確認する |
| ポート 1313 が使用中 | 起動中の `hugo server` を終了するか、`--port 1314` を付ける |
