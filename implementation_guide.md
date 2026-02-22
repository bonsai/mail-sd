# ImgMonopoly - 実装ガイド

## 概要

このドキュメントは、ImgMonopolyシステムの改良版実装について説明します。元の`main.py`をより保守性が高く、拡張しやすい構造に再設計しました。

## ファイル構成

```
c:\Users\dance\zone\
├── main.py                    # 元の実装（参考用）
├── main_improved.py           # 改良版メインプログラム
├── utils.py                   # 共通ユーティリティ
├── query_db.py                # データベースクエリツール
├── setup.py                   # セットアップスクリプト
├── requirements.txt           # 依存パッケージリスト
├── config_template.yaml       # 設定ファイルテンプレート
└── readme.md                  # 元のREADME
```

## 主な改善点

### 1. モジュール化と責任分離

#### 元の実装の問題点
- すべての機能が1つのクラスに集約
- エラーハンドリングが不十分
- 設定がハードコードされている

#### 改良版の構造
```
ImgMonopoly (メインアプリケーション)
├── Logger (ロギング管理)
├── ConfigManager (設定管理)
├── DatabaseManager (データベース操作)
├── ImageProcessor (AI画像分析)
└── ImageClassifier (画像分類)
```

### 2. 高度なエラーハンドリング

```python
# 改良前
try:
    # 処理
except Exception as e:
    print(f"[ERROR] {filename}: {str(e)}")

# 改良後
try:
    # 処理
except Exception as e:
    self.logger.error(f"画像処理エラー: {image_path} - {e}", exc_info=True)
    self.db_manager.log_processing(file_hash, "classification", "error", "", str(e))
    return "error"
```

### 3. 詳細なログ記録

- ファイルごとの処理状態
- エラーの詳細情報
- 処理履歴のデータベース記録
- 複数のログレベル（DEBUG, INFO, WARNING, ERROR）

### 4. 拡張可能な設定管理

```yaml
# 設定例
processing:
  enable_text_extraction: true
  enable_classification: true
  confidence_threshold: 0.7
  max_tokens: 256

storage:
  keep_original: false
  organize_by_date: true
  organize_by_category: true
```

### 5. データベース機能の拡張

#### 元の実装
```sql
CREATE TABLE images (
    hash TEXT PRIMARY KEY, 
    path TEXT, 
    category TEXT, 
    tags TEXT, 
    summary TEXT, 
    processed_date TEXT
)
```

#### 改良版
```sql
CREATE TABLE images (
    hash TEXT PRIMARY KEY, 
    path TEXT NOT NULL, 
    filename TEXT NOT NULL,
    category TEXT,
    tags TEXT,
    summary TEXT,
    processed_date TEXT NOT NULL,
    file_size INTEGER,
    image_width INTEGER,
    image_height INTEGER,
    created_date TEXT
);

CREATE TABLE processing_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    image_hash TEXT,
    action TEXT,
    details TEXT,
    timestamp TEXT,
    status TEXT,
    error_message TEXT
);
```

## 使用方法

### 1. セットアップ

```bash
# 依存関係のインストール
pip install -r requirements.txt

# セットアップスクリプトの実行
python setup.py
```

### 2. 基本的な使用

```bash
# デフォルト設定で実行
python main_improved.py

# 特定のフォルダを処理
python main_improved.py C:\path\to\images

# カスタム設定ファイルを使用
python main_improved.py --config custom_config.yaml
```

### 3. データベースクエリ

```bash
# 画像を検索
python query_db.py db/index.sqlite --search "スクリーンショット"

# カテゴリ統計を表示
python query_db.py db/index.sqlite --categories

# 処理統計を表示
python query_db.py db/index.sqlite --stats --days 7

# データをエクスポート
python query_db.py db/index.sqlite --export results.json --category-filter Screenshot
```

## 設定項目

### 基本設定
- `inbox`: 入力フォルダのパス
- `archive`: アーカイブフォルダのパス
- `batch_size`: バッチ処理サイズ
- `model_name`: 使用するAIモデル
- `log_level`: ログレベル

### 処理設定
- `enable_text_extraction`: テキスト抽出の有効/無効
- `enable_classification`: 画像分類の有効/無効
- `confidence_threshold`: 分類信頼度の閾値
- `max_tokens`: AIモデルの最大トークン数

### ストレージ設定
- `keep_original`: 元ファイルを保持するか
- `organize_by_date`: 日付別に整理するか
- `organize_by_category`: カテゴリ別に整理するか

## エラーハンドリング

### 発生する可能性があるエラー

1. **メモリ不足エラー**
   ```python
   except torch.cuda.OutOfMemoryError:
       self.logger.error("GPUメモリ不足")
       # CPUにフォールバックする処理
   ```

2. **ファイルアクセスエラー**
   ```python
   except (PermissionError, FileNotFoundError) as e:
       self.logger.error(f"ファイルアクセスエラー: {e}")
   ```

3. **AIモデルエラー**
   ```python
   except RuntimeError as e:
       if "CUDA" in str(e):
           self.logger.error("CUDAエラー、CPUモードで再試行")
       else:
           raise
   ```

### リカバリー処理

- 自動的にCPUモードにフォールバック
- 部分的な処理結果の保存
- エラー履歴の記録
- 次回実行時の再開機能

## パフォーマンス最適化

### 1. メモリ管理
```python
# 明示的なメモリ解放
with torch.no_grad():
    generated_ids = self.model.generate(**inputs, max_new_tokens=max_tokens)

# GPUメモリの解放
if torch.cuda.is_available():
    torch.cuda.empty_cache()
```

### 2. バッチ処理
```python
# 設定可能なバッチサイズ
batch_size = self.config.get("batch_size", 5)
```

### 3. 効率的なファイル処理
```python
# ファイルハッシュの計算（チャンク単位）
def get_file_hash(filepath: str, algorithm: str = "sha256") -> str:
    hash_obj = hashlib.new(algorithm)
    with open(filepath, 'rb') as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_obj.update(chunk)
    return hash_obj.hexdigest()
```

## セキュリティ考慮事項

### 1. パス検証
```python
def is_safe_path(path: str, base_path: str) -> bool:
    """パスが安全かどうかを確認（ディレクトリトラバーサル対策）"""
    abs_path = os.path.abspath(path)
    abs_base = os.path.abspath(base_path)
    return abs_path.startswith(abs_base)
```

### 2. ファイルタイプ検証
```python
# 拡張子の検証
supported_formats = self.config.get("supported_formats", [".png", ".jpg", ".jpeg"])
if not any(filename.lower().endswith(ext) for ext in supported_formats):
    continue
```

## 今後の拡張予定

1. **Webインターフェース**の追加
2. **リアルタイム監視**機能
3. **クラウドストレージ**連携
4. **カスタムAIモデル**のサポート
5. **並列処理**の改善
6. **データのビジュアライゼーション**

## トラブルシューティング

### よくある問題と解決方法

1. **GPUメモリ不足**
   - `batch_size`を1に減らす
   - CPUモードで実行
   - 画像サイズを縮小

2. **モデルダウンロードエラー**
   - インターネット接続を確認
   - プロキシ設定を確認
   - 手動でモデルをダウンロード

3. **データベースロックエラー**
   - 同時実行を避ける
   - データベースの最適化
   - バックアップからの復元

この改良版により、ImgMonopolyはより堅牢で、保守しやすく、拡張しやすいシステムとなりました。