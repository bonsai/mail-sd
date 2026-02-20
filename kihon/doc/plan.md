## 資格試験対策アプリ 全体設計メモ

このドキュメントは、`kihon/plan` に散らばっているメモを基に、
「日本の資格試験対策に特化した学習アプリ」の要件と設計の軸を整理したもの。

- 5問ずつ・細切れ時間で解けること
- 苦手な問題を繰り返し出題して定着させること
- JSON / JSONL ベースでデータ構造を統一すること
- フロントエンドはバニラ JS、バックエンドは Python、DB は JSONL ファイル

---

## 1. コンセプト・価値提供

- 日本の各種資格試験（例: 宅建士など）に対応する汎用的な対策アプリ
- 「5問 × 細切れ時間」で、通勤時間やスキマ時間でも続けられる
- 苦手な問題ほど頻繁に出題し、得意な問題は間隔を伸ばしていく
- 問題・学習履歴・アルゴリズムをすべて JSON で扱い、拡張しやすくする

---

## 2. 全体アーキテクチャ

### 2.1 Web サービス構成

- フロントエンド
  - スマホ利用前提の Web アプリ
  - フレームワーク無しのバニラ JavaScript＋HTML＋CSS
  - JSON / JSONL 形式の API 応答を扱う

- バックエンド
  - Python（FastAPI や Flask などを想定）
  - JSON API を提供し、学習ロジック・復習ロジックを実装

- データストア
  - サーバー側ファイルとしての JSONL（行ごとに 1 レコード）
  - `questions.jsonl`, `progress.jsonl`, `sessions.jsonl` などに分割

### 2.2 JSONL ベースの DB 方針

- 1 行 = 1 レコードの JSON オブジェクト
- 追記主体（append-only）で書き込みし、定期的に圧縮・集約
- 小規模な個人用/試作フェーズでは JSONL のみで完結
- 大規模化したら Firestore や RDB への移行も視野に入れる

---

## 3. データモデル（JSON / JSONL）

### 3.1 問題データ `Question`

- 主なフィールド
  - `questionId`: 文字列（例: `"q_0001"`)
  - `category`: 資格種別＋分野（例: `"宅建士 / 権利関係"`）
  - `difficulty`: 1〜5 の難易度
  - `type`: 問題形式（例: `"multiple-choice"`）
  - `questionText`: 問題文
  - `options`: 選択肢配列（`key`, `text`）
  - `correctAnswer`: 正解の `key`
  - `explanation`: 解説文

### 3.2 学習セッション `Session`

- 「5問」のまとまりを表現
- 主なフィールド
  - `sessionId`
  - `userId`
  - `questions`: 出題した `questionId` の配列（5件）
  - `startTime`, `endTime`
  - `answers`: 各問題に対する回答結果
    - `questionId`
    - `selectedOption`
    - `isCorrect`
    - `responseTime`

### 3.3 学習状態・間隔反復 `UserQuestionProgress`

- 各ユーザー×各問題ごとの学習状態
- 主なフィールド
  - `userId`
  - `questionId`
  - `easeFactor` (例: 2.5〜1.3)
  - `interval` (次回出題までの日数)
  - `nextReviewDate`
  - `totalAttempts`
  - `correctAttempts`

### 3.4 JSONL ファイル構造

- `questions.jsonl`
  - 各行が `Question` オブジェクト
- `progress.jsonl`
  - 各行が `UserQuestionProgress` のスナップショット
- `sessions.jsonl`
  - 各行が `Session` 情報
- Python バックエンド側で読み込み・フィルタリング・集約を行う

---

## 4. 主要機能とフロー

### 4.1 5問単位の出題ロジック

- ユーザーが学習開始
  - API がユーザーの学習状態を参照
  - `nextReviewDate` が「今日以前」の問題を優先して 5 問選定
- 選定した問題 ID を元に問題データを取得し、JSON でフロントへ返す
- フロント側は 1 問ずつ表示し、回答ごとに API へ POST

### 4.2 「苦手を繰り返す」復習メカニズム

- SM-2 や FSRS に代表される間隔反復アルゴリズムを採用
- 正解した問題
  - `interval` を伸ばし、`easeFactor` を上方修正
- 不正解の問題
  - `interval` を短く、あるいは 0 にリセットし、すぐに再出題
- `nextReviewDate` を更新して、次回出題タイミングを管理

### 4.3 解答・フィードバック

- 解答送信 API
  - 問題 ID、選択肢、回答時間などを受け取る
  - 正誤判定・解説文を返却
  - 同時に学習状態（easeFactor / interval / nextReviewDate）を更新

### 4.4 学習統計・可視化

- 主な指標
  - 累積正答率
  - 分野別正答率
  - 学習時間帯・学習時間
  - 復習「完了」問題数
- フロント側でグラフ表示し、モチベーション維持につなげる

---

## 5. Python バックエンドによる API 設計

### 5.1 基本構成

- FastAPI で REST API を実装
- CORS 設定を行い、フロントエンド（バニラ JS）からのアクセスを許可
- 代表的なエンドポイント
  - `GET /api/v1/questions/next`
  - `POST /api/v1/sessions`
  - `POST /api/v1/sessions/{sessionId}/answers`
  - `GET /api/v1/users/{userId}/stats`

### 5.2 JSONL ファイルとの連携

- API ハンドラ内で JSONL ファイルを開き、必要なレコードのみを抽出
- 書き込みは基本的に追記で行い、メンテナンス時に集約処理を行う
- テストフェーズではローカルファイルのみ、本番運用ではストレージサービス利用も検討

---

## 6. ML 活用の方向性

### 6.1 ML にやらせたいこと

- 出題のパーソナライズ
  - ユーザーごとの忘却曲線を学習し、最適な復習タイミングを予測
- 問題レコメンド
  - 苦手分野・関連問題の推薦
- 学習者状態の推定
  - 回答時間などから「自信のなさ」や「あいまいさ」を推定

### 6.2 具体的アプローチ

1. FSRS などの最新間隔反復アルゴリズムの導入
   - 安定性・難易度・想起確率をモデル化し、復習間隔を最適化
2. レコメンデーションシステム
   - コンテンツベース / 協調フィルタリングで「次に解くべき問題」を推薦
3. 深層学習による次問題予測
   - 学習履歴を時系列データとして扱い、RNN / Transformer で「次に解く問題」や「正解確率」を予測

### 6.3 Firebase × Hono × ML の連携

- Firestore をデータレイクとして利用
  - 学習履歴・回答ログをすべて蓄積
- バッチ処理とリアルタイム推論を分離
  - 重い学習・計算は Cloud Run / Cloud Functions で定期実行
  - Hono API は事前計算された結果を参照して高速に応答

---

## 7. 開発フェーズ案

1. フェーズ 1: ベース機能
   - 認証、問題出題（5問）、解答・解説表示
   - SM-2 をベースにしたシンプルな間隔反復
2. フェーズ 2: FSRS 導入
   - FSRS ベースの復習間隔最適化
   - 分野別統計・可視化
3. フェーズ 3: ML 強化
   - レコメンド・深層学習モデルを追加
   - 学習状態推定や高度なパーソナライズ

この Markdown をベースに、今後は個別の仕様（API スキーマ、画面遷移図、データスキーマ詳細など）を段階的に細かくしていく。

