# MiniSIEM

MiniSIEMは、ログの収集・保存・検索・分析を通してSIEMの基本的な仕組みを学ぶためのプロジェクトです。

現在はPhase 0〜1として、Djangoバックエンド、`logs`アプリ、`alerts`アプリ、テスト環境の土台だけを構築しています。LogEventモデル、API、PostgreSQL接続、検索、検知ロジックはまだ実装していません。

## 必要な環境

- Python 3.11
- PostgreSQLクライアント（Phase 0〜1では接続しません）

## セットアップ

リポジトリ直下で仮想環境を作成し、固定済みの依存ライブラリをインストールします。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

## データベースの初期化

Phase 0〜1ではDjango標準のSQLiteを使用します。生成される`backend/db.sqlite3`はGit管理対象外です。

```bash
python backend/manage.py migrate
```

## 開発サーバー

```bash
python backend/manage.py runserver
```

起動後、Django Adminのログイン画面を <http://127.0.0.1:8000/admin/login/> で確認できます。管理画面へログインする場合のみ、別途`createsuperuser`を実行してください。

## 動作確認

```bash
python backend/manage.py check
pytest
```

## ドキュメント

- [仕様書](docs/specification.md)
- [開発計画書](docs/development-plan.md)
