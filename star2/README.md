# UI部品の見本と撮影スクリプト（★2・40部品）

★1と同じ仕組みです。準備（Python・Playwright・ffmpeg のインストール）は★1の README.md を見てください。
（作成日：2026-12-17）

## フォルダの中身
| ファイル | 何をするものか |
|---|---|
| `index.html` | ★2の見本アプリ。ブラウザで開くと自分で触れる |
| `capture.py` | 見本アプリを自動で操作して、PNGとGIFを作るプログラム |
| `output/` | 出来上がった画像（部品ごとに PNG と GIF が1つずつ） |

## 画像とGIFを作る
VS Codeでこのフォルダ（star2）を開き、ターミナルで次を実行します（5分ほどかかります）。
```
python capture.py
```
一部だけ作り直すときは、名前の一部を付けます。
```
python capture.py slider
python capture.py 05
```

## 見本アプリの画面の切り替え
`index.html` のあとに `?screen=名前` を付けると、その画面から始まります。
（例：GitHub Pages なら `https://（ユーザー名）.github.io/（リポジトリ名）/star2/?screen=graph`）

| 名前 | 画面 | 入っている主な部品 |
|---|---|---|
| `home`（省略時） | 記録 | FAB、Carousel、Alert、Swipe Action、Long press、Context menu、Drag & drop、Bottom sheet、Snackbar、Undo、Avatar、Navigation drawer |
| `add` | 記録を追加 | Steps、Form、Autocomplete、Chips、Date picker、Stepper、Slider、Upload、Action sheet |
| `graph` | グラフ | Skeleton、Chart、Segmented button、Toolbar、Activity view（共有シート） |
| `history` | 履歴 | Calendar、Infinite scroll |
| `photos` | 写真 | Collection / Grid |
| `fav` | お気に入り | Empty |
| `help` | ヘルプ | Accordion |
| `onboarding` | はじめての説明 | Onboarding、Page control |
| `splash` | 起動画面 | Splash screen |
| `homescreen` | スマホのホーム画面 | Widget（イメージ） |
| `pc` | PC版の画面 | Sidebar、Breadcrumb、Pagination、Hover、Tooltip |

## マウスでの操作のしかた（PCで触るとき）
- **スワイプ**：一覧の行を押したまま左に動かす → 「削除」が出る
- **長押し**：一覧の行を押したまま0.5秒待つ → メニューが出る
- **並び替え**：行の右端の「⠿」を押したまま上下に動かす
- **PC版（?screen=pc）** は横長の画面向けです。ブラウザの幅を広くして開いてください

## 注意（記事に書くとよいこと）
- すべて Web で再現した「イメージ」です。本物の iPhone・Android の部品とは見た目が少し違います
- Widget と Activity view（共有シート）は OS の機能なので、Webアプリ（PWA）では本物は作れません。見本は「それっぽい絵」です
