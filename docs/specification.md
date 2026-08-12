# MiniSIEM 仕様書 v0.1

## 1. プロジェクト概要

### 1.1 プロジェクト名

**MiniSIEM**

### 1.2 目的

MiniSIEMは、各種システムから発生するログを収集・保存・検索・分析することで、SIEM（Security Information and Event Management）の基本的な仕組みを実装しながら学習するためのセキュリティプロジェクトである。

単なるログビューアではなく、段階的に以下の機能まで発展させる。

1. ログ収集
2. ログ保存
3. ログ正規化
4. 検索・フィルタリング
5. 集計・可視化
6. ルールベース検知
7. アラート生成
8. インシデント調査支援
9. iOS通知・モバイル監視

---

## 2. プロジェクト方針

### 2.1 基本方針

MiniSIEMは既存のアプリケーションとは分離し、独立したGitHubリポジトリとして開発する。

学習目的ではあるが、可能な限り実際のSIEMやセキュリティ監視システムに近い設計思想を採用する。

### 2.2 重視するポイント

- コードを書くことだけを目的にしない
- SIEMの各構成要素の役割を理解する
- セキュリティ上の理由を理解して設計する
- 後から機能追加しやすい構造にする
- ログデータの真正性・安全性を意識する
- テスト可能な設計にする
- 最初から過剰に複雑な構成にしない

---

## 3. 想定アーキテクチャ

```text
[ログ発生元]
  ├─ Django
  ├─ Web Server
  ├─ 認証システム
  ├─ テスト用ログジェネレーター
  └─ 将来：外部システム
        ↓
[Log Ingestion API]
        ↓
[Validation / Normalization]
        ↓
[PostgreSQL]
        ↓
[Search / Detection Engine]
        ↓
[Web Dashboard]
        ↓
[Alert]
        ↓
[将来：iOS App]
```

---

## 4. 技術スタック

### Backend

- Python
- Django
- Django REST Framework

### Database

- PostgreSQL

### Frontend

v0.1では以下のいずれかを採用する。

- Django Template
- HTML / CSS / JavaScript

フロントエンド専用フレームワークは初期段階では導入しない。

### Development

- Git
- GitHub
- Python virtual environment

### Testing

- pytest
- pytest-django

### 将来的な候補

- Docker
- Docker Compose
- Redis
- Celery
- WebSocket
- Swift / SwiftUI
- Push Notification
- OpenTelemetry
- GeoIP

---

# 5. リポジトリ構成

初期構成は以下を基本とする。

```text
MiniSIEM/
├── backend/
│   ├── config/
│   ├── logs/
│   ├── alerts/
│   ├── manage.py
│   └── requirements.txt
│
├── docs/
│   ├── specification.md
│   ├── development-plan.md
│   └── architecture.md
│
├── tests/
│
├── .gitignore
├── README.md
└── LICENSE
```

Docker導入後は必要に応じて以下を追加する。

```text
docker/
docker-compose.yml
Dockerfile
```

---

# 6. v0.1 スコープ

v0.1では「ログを受け取り、保存し、検索できる状態」を完成条件とする。

## 必須機能

### 6.1 ログ受信

REST APIを通じてJSON形式のログを受信する。

例：

```json
{
  "timestamp": "2026-08-12T18:20:31+09:00",
  "source": "django",
  "level": "WARNING",
  "event_type": "login_failed",
  "username": "user123",
  "ip_address": "192.168.1.20",
  "endpoint": "/api/login/",
  "message": "Invalid password"
}
```

---

## 6.2 ログ保存

受信したログはPostgreSQLへ保存する。

### LogEventモデル

以下のフィールドを持つ。

#### id

- UUID
- 主キー

#### timestamp

ログが実際に発生した日時。

#### received_at

MiniSIEMがログを受信した日時。

#### source

ログの発生元。

例：

```text
django
nginx
auth
system
test-generator
```

#### level

ログレベル。

以下を基本値とする。

```text
DEBUG
INFO
WARNING
ERROR
CRITICAL
```

#### event_type

イベントの種類。

例：

```text
login_success
login_failed
logout
permission_changed
api_request
server_error
```

#### username

イベントに関連するユーザー。

存在しない場合はNULLを許可する。

#### ip_address

送信元IPアドレス。

IPv4・IPv6に対応する。

#### endpoint

アクセスされたURLまたはAPI Endpoint。

#### message

ログ本文。

#### raw_data

受信した元のJSONデータ。

JSONFieldとして保存する。

---

# 7. ログ正規化

外部から受信するログ形式が異なっても、MiniSIEM内部では共通形式として扱えるようにする。

正規化後の基本形式：

```text
timestamp
source
level
event_type
username
ip_address
endpoint
message
raw_data
```

v0.1では単一JSON形式のみ対応する。

将来的に複数形式へ拡張する。

---

# 8. API仕様

## 8.1 ログ登録

```http
POST /api/v1/logs/
```

### Request

```json
{
  "timestamp": "2026-08-12T18:20:31+09:00",
  "source": "django",
  "level": "WARNING",
  "event_type": "login_failed",
  "username": "user123",
  "ip_address": "192.168.1.20",
  "endpoint": "/api/login/",
  "message": "Invalid password"
}
```

### Response

成功時：

```http
201 Created
```

```json
{
  "id": "UUID",
  "status": "created"
}
```

---

## 8.2 ログ一覧

```http
GET /api/v1/logs/
```

---

## 8.3 ログ詳細

```http
GET /api/v1/logs/{id}/
```

---

# 9. 検索・フィルター

以下の条件で検索できること。

## ログレベル

```text
INFO
WARNING
ERROR
CRITICAL
```

## Source

例：

```text
django
nginx
auth
```

## Event Type

例：

```text
login_failed
login_success
```

## IP Address

完全一致を基本とする。

## Username

ユーザー名による検索。

## Keyword

messageを対象とした部分一致検索。

## Date Range

```text
開始日時
終了日時
```

---

# 10. Webダッシュボード

初期ダッシュボードでは以下を表示する。

## ログ一覧

表示項目：

```text
Timestamp
Level
Source
Event Type
Username
IP Address
Message
```

---

## ログ詳細

ログをクリックすると以下を表示する。

```text
ID
Timestamp
Received At
Source
Level
Event Type
Username
IP Address
Endpoint
Message
Raw Data
```

---

# 11. セキュリティ要件

MiniSIEMそのものが攻撃対象になる可能性を考慮する。

## 11.1 入力値検証

APIへ送信されたデータは必ずSerializer等を通して検証する。

---

## 11.2 サイズ制限

messageおよびraw_dataには最大サイズを設定する。

大量データ送信によるDoSを防ぐ。

---

## 11.3 SQL Injection

ORMを利用し、生SQLの使用を極力避ける。

---

## 11.4 XSS

ログ本文は信頼できないデータとして扱う。

HTMLとして直接レンダリングしない。

---

## 11.5 API認証

v0.1のローカル開発では簡易構成でもよい。

外部公開前にはAPI KeyまたはToken認証を必須とする。

---

## 11.6 Sensitive Data

パスワード・APIキー・アクセストークン等の秘密情報をログへ保存しない。

---

## 11.7 ログ改ざん

将来的には、ログの削除・変更権限を制限する。

ログデータは原則として追記型として扱う。

---

# 12. v0.2 検知ルール

v0.2からルールベース検知機能を追加する。

例：

## Brute Force Detection

条件：

```text
同一IP
AND
event_type = login_failed
AND
5分以内
AND
5回以上
```

結果：

```text
Alert生成
severity = HIGH
```

---

# 13. Alertモデル

将来的に以下を持つ。

```text
id
title
description
severity
rule_name
source_ip
username
first_seen
last_seen
event_count
status
created_at
```

Severity：

```text
LOW
MEDIUM
HIGH
CRITICAL
```

Status：

```text
OPEN
INVESTIGATING
RESOLVED
FALSE_POSITIVE
```

---

# 14. インシデント調査と5W

MiniSIEMではログから以下の情報を確認できることを目指す。

## Who

誰が関係したか。

```text
username
ip_address
```

## What

何が発生したか。

```text
event_type
message
```

## When

いつ発生したか。

```text
timestamp
```

## Where

どこで発生したか。

```text
source
endpoint
```

## Why

なぜ発生した可能性があるか。

複数ログの時系列・関連イベントから分析する。

---

# 15. v0.3 ダッシュボード

将来的に以下を追加する。

- 総ログ件数
- ERROR件数
- CRITICAL件数
- ログレベル別集計
- Source別集計
- Event Type別集計
- IP別イベント件数
- 時系列グラフ
- アラート一覧

---

# 16. iOSアプリ

iOSアプリはログ処理の中心にはしない。

MiniSIEM Backendのモバイルクライアントとして使用する。

主な用途：

- CRITICAL Alert通知
- HIGH Alert通知
- Alert一覧
- Alert詳細
- ログ簡易検索
- インシデント状況確認

詳細なログ調査はWebダッシュボードで行う。

---

# 17. 非機能要件

## 可読性

コードは責務ごとに分離する。

## テスト

主要なAPI・モデル・検知ロジックにはテストを書く。

## 拡張性

ログ収集方式を追加できる構造とする。

## 可観測性

MiniSIEM自身のエラーもログとして確認できるようにする。

## ドキュメント

重要な設計判断はdocsディレクトリに残す。

---

# 18. v0.1 完成条件

以下をすべて満たした時点でv0.1完成とする。

- Djangoプロジェクトが起動する
- PostgreSQLへ接続できる
- LogEventモデルが存在する
- REST APIからログを登録できる
- ログ一覧を取得できる
- ログ詳細を取得できる
- Web画面でログを確認できる
- Levelで絞り込める
- Sourceで絞り込める
- IP Addressで検索できる
- Keyword検索できる
- 日時範囲を指定できる
- 基本的なAPIテストが存在する
- READMEに起動方法が記載されている