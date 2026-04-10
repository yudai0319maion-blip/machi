# 食材リスト自動生成アプリ

Flask で作成した、献立から必要な食材を自動集計するアプリです。  
PWA 対応済みで、iPhone の「ホーム画面に追加」からオフライン閲覧できます。

## 主な機能

- レシピ登録・編集・削除
- 人数と回数を指定して食材を自動集計
- PWA 対応（ホーム画面追加・オフライン表示）

## 動作環境

- Python 3.14 以降（3.10+ でも概ね可）
- macOS / Windows / Linux

## セットアップ

```bash
cd "/Users/yudai0319/Desktop/食材リスト自動生成アプリ"
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/pip install -r requirements.txt
```

## 起動方法

```bash
cd "/Users/yudai0319/Desktop/食材リスト自動生成アプリ"
.venv/bin/python app.py
```

ブラウザで以下を開きます。

- http://127.0.0.1:8080

## iPhone でホーム画面に追加する手順

1. iPhone の Safari でアプリURLを開く
2. 共有ボタンをタップ
3. 「ホーム画面に追加」を選択
4. 追加後、ホーム画面アイコンから起動

## オフライン表示について

- オンライン時に一度「食材リスト生成」画面まで表示すると、最新のリストを保存します
- オフライン時は保存済みの最新リストを表示します
- 初回アクセス時や未保存の場合は、オフライン表示用メッセージが表示されます

## 主要ファイル

- `app.py`: Flask アプリ本体
- `database.py`: DB 接続・初期化
- `templates/`: HTML テンプレート
- `static/manifest.json`: PWA マニフェスト
- `static/service-worker.js`: Service Worker
- `static/offline.html`: オフライン表示ページ

## 補足

- 開発用サーバー（`debug=True`）で動作しています
- 本番公開時は HTTPS 環境で運用してください（PWA 利用のため）
