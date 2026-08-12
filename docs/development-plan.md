# MiniSIEM 開発計画書 v0.1

## 1. 開発目標

MiniSIEMを段階的に構築し、最終的に以下の流れを実装する。

```text
ログ生成
↓
ログ収集
↓
入力検証
↓
正規化
↓
保存
↓
検索
↓
集計
↓
相関分析
↓
検知
↓
アラート
↓
インシデント調査
↓
iOS通知
```

初期開発ではログ収集・保存・検索に集中する。

---

# 2. 開発原則

## 2.1 一度に作りすぎない

各フェーズで動作確認を行い、正常に動く状態を維持する。

## 2.2 理解してから実装する

Codexがコードを生成した場合でも、重要なコードは以下を確認する。

- なぜ必要なのか
- 入力は何か
- 出力は何か
- どの責務を持つか
- セキュリティ上の意味は何か

## 2.3 小さいPull Requestを作る

一つのPRに多数の機能を詰め込まない。

原則として1PR = 1目的とする。

## 2.4 テストを残す

機能追加時は可能な限りテストを同時に追加する。

---

# 3. Phase 0 — プロジェクト作成

## 目的

MiniSIEM開発環境を作る。

## タスク

- GitHubに`MiniSIEM`リポジトリを作成
- ローカルへclone
- README作成
- .gitignore作成
- docsディレクトリ作成
- Python仮想環境作成
- Djangoインストール
- Django REST Frameworkインストール
- pytest導入
- pytest-django導入
- PostgreSQL接続ライブラリ導入

## 完了条件

```bash
python manage.py runserver
```

でDjangoが起動する。

---

# 4. Phase 1 — Django基本構成

## 目的

Backendの土台を作る。

## タスク

Django Project：

```text
config
```

Apps：

```text
logs
alerts
```

初期段階では`logs`を中心に開発する。

`alerts`は後のPhaseで実装する。

## 完了条件

Django Adminへアクセスできる。

---

# 5. Phase 2 — PostgreSQL接続

## 目的

ログ保存用DBを構築する。

## タスク

- PostgreSQL作成
- DATABASE設定
- 環境変数化
- `.env`対応
- migration実行

## セキュリティ

以下をGitへcommitしない。

```text
DB_PASSWORD
SECRET_KEY
API_KEY
```

## 完了条件

DjangoからPostgreSQLへ接続できる。

---

# 6. Phase 3 — LogEventモデル

## 目的

ログを保存できるデータ構造を作る。

## 実装対象

```python
LogEvent
```

主要フィールド：

```text
id
timestamp
received_at
source
level
event_type
username
ip_address
endpoint
message
raw_data
```

## タスク

- Model作成
- Migration作成
- Admin登録
- Model test作成

## 完了条件

Django AdminからLogEventを作成・確認できる。

---

# 7. Phase 4 — Log Ingestion API

## 目的

外部システムからログを受信できるようにする。

## Endpoint

```http
POST /api/v1/logs/
```

## タスク

- Serializer作成
- View作成
- URL設定
- Input Validation
- API Test作成

## テストケース

### 正常

正しいログを送信すると201。

### 異常

以下の場合は400。

```text
timestamp不正
level不正
IP Address不正
必須フィールド不足
messageサイズ超過
```

## 完了条件

curlからログを登録できる。

---

# 8. Phase 5 — Log Query API

## 目的

保存されたログを取得・検索できるようにする。

## Endpoint

```http
GET /api/v1/logs/
GET /api/v1/logs/{id}/
```

## フィルター

```text
level
source
event_type
username
ip_address
start_time
end_time
keyword
```

## ソート

デフォルト：

```text
timestamp DESC
```

## Pagination

大量ログを想定し、ページネーションを導入する。

## 完了条件

APIから条件指定検索ができる。

---

# 9. Phase 6 — Webログビューア

## 目的

ブラウザからログを確認できるようにする。

## 画面

### Log List

テーブル表示：

```text
Timestamp
Level
Source
Event Type
Username
IP
Message
```

### Log Detail

全項目を表示する。

### Filter

```text
Level
Source
Event Type
IP
Username
Keyword
Date Range
```

## 完了条件

APIを直接操作しなくてもブラウザ上でログ調査できる。

---

# 10. Phase 7 — Test Log Generator

## 目的

実際の攻撃シナリオを模擬するログを生成する。

## 生成対象

### 通常ログ

```text
login_success
logout
api_request
```

### 異常ログ

```text
login_failed
permission_denied
server_error
```

## CLI例

```bash
python manage.py generate_test_logs
```

## 完了条件

任意の件数のテストログを生成できる。

---

# 11. Phase 8 — Brute Force Detection

## 目的

初めてのセキュリティ検知ルールを実装する。

## Rule

```text
event_type = login_failed

AND

同一IP

AND

5分以内

AND

5件以上
```

## 処理

```text
LogEvent
↓
Detection Rule
↓
条件一致
↓
Alert生成
```

## 完了条件

ブルートフォースを模擬したログからAlertが生成される。

---

# 12. Phase 9 — Alert管理

## Alert Model

```text
id
title
severity
description
rule_name
source_ip
username
first_seen
last_seen
event_count
status
created_at
```

## Dashboard

以下を表示する。

```text
OPEN Alerts
HIGH Alerts
CRITICAL Alerts
```

## 完了条件

検知結果をログとは別に管理できる。

---

# 13. Phase 10 — Dashboard

## 目的

大量ログの傾向を視覚化する。

## Metrics

```text
Total Logs
INFO
WARNING
ERROR
CRITICAL
Alerts
```

## Graph

```text
時間別ログ件数
Level別ログ件数
Source別ログ件数
Event Type別ログ件数
Top IP Addresses
```

---

# 14. Phase 11 — Docker

## 目的

MiniSIEMを再現可能な環境にする。

## Containers

```text
django
postgres
```

将来：

```text
redis
worker
```

## 完了条件

以下で開発環境が起動する。

```bash
docker compose up
```

---

# 15. Phase 12 — API Authentication

外部からログを受信できるようにする場合は認証を導入する。

候補：

```text
API Key
Token Authentication
```

ログ送信元ごとに認証情報を分ける設計を検討する。

---

# 16. Phase 13 — iOS Client

Backendの主要機能完成後に開始する。

## iOSで実装する機能

### Alert List

```text
CRITICAL
HIGH
MEDIUM
LOW
```

### Alert Detail

関連ログを確認する。

### Push Notification

HIGH / CRITICALのみ通知対象。

### Search

簡易ログ検索。

## 技術

```text
Swift
SwiftUI
URLSession
async/await
```

---

# 17. Git Branch戦略

基本：

```text
main
```

機能単位でbranchを作る。

例：

```text
feat/project-setup
feat/log-event-model
feat/log-ingestion-api
feat/log-search
feat/web-log-viewer
feat/brute-force-detection
feat/alert-system
feat/dashboard
feat/docker
feat/ios-client
```

バグ修正：

```text
fix/xxxxx
```

リファクタリング：

```text
refactor/xxxxx
```

---

# 18. Pull Request方針

各PRには以下を書く。

## What

何を変更したか。

## Why

なぜ変更したか。

## How

どのように実装したか。

## Test

どう確認したか。

---

# 19. Codexへの開発ルール

Codexは以下のルールを守ること。

1. 既存コードを確認してから変更する
2. 不要な大規模リファクタリングを行わない
3. 1回の作業では1つの目的に集中する
4. セキュリティ上重要な処理には理由をコメントまたは説明する
5. ハードコードされた秘密情報を追加しない
6. 変更後はテストを実行する
7. 既存テストを壊さない
8. 新機能には可能な限りテストを追加する
9. 仕様書と矛盾する場合は勝手に仕様変更しない
10. 判断が必要な場合は実装前に問題点を提示する
11. ライブラリ追加は最小限にする
12. ログデータは信頼できない入力として扱う
13. XSS・SQL Injection・DoSを考慮する
14. パスワードやTokenをログへ記録しない
15. 変更内容を作業終了時に説明する

---

# 20. 最初のPull Request

最初のPRは以下とする。

```text
feat/project-setup
```

## 内容

- MiniSIEMディレクトリ構成作成
- Django project作成
- logs app作成
- PostgreSQL接続準備
- pytest環境構築
- README追加
- docs追加
- .gitignore追加

この段階ではLogEventの本格実装は行わない。

---

# 21. 開発マイルストーン

## Milestone 1

**Log Collection**

```text
ログを受信してDBへ保存できる
```

## Milestone 2

**Log Investigation**

```text
ログを検索・調査できる
```

## Milestone 3

**Detection**

```text
不審な挙動を自動検知できる
```

## Milestone 4

**Alerting**

```text
検知結果をAlertとして管理できる
```

## Milestone 5

**Visualization**

```text
Dashboardで状況を把握できる
```

## Milestone 6

**Mobile Monitoring**

```text
iPhoneから重大Alertを確認できる
```

---

# 22. 最終的な学習目標

MiniSIEMを完成させることで、以下を実装レベルで理解する。

```text
Log
Event
Normalization
SIEM
Detection Rule
Correlation
Alert
Incident
IOC
Authentication
REST API
PostgreSQL
Docker
Security Monitoring
```

単語として覚えるのではなく、

**「なぜSIEMがその機能を必要としているのか」**

をコード・ログ・データベース・APIを通して説明できる状態を目標とする。