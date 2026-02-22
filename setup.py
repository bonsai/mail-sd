#!/usr/bin/env python3
"""
ImgMonopoly セットアップスクリプト

このスクリプトは、ImgMonopolyの初期設定を行います。
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path
from typing import List, Dict, Any

def check_python_version():
    """Pythonのバージョンをチェック"""
    if sys.version_info < (3, 8):
        print("エラー: Python 3.8以上が必要です")
        print(f"現在のバージョン: {sys.version}")
        sys.exit(1)
    print(f"✓ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")

def check_gpu_support():
    """GPUサポートをチェック"""
    try:
        import torch
        if torch.cuda.is_available():
            gpu_count = torch.cuda.device_count()
            gpu_name = torch.cuda.get_device_name(0)
            print(f"✓ GPUサポートあり: {gpu_name} ({gpu_count}台)")
            return True
        else:
            print("⚠ GPUサポートなし（CPUモードで動作します）")
            return False
    except ImportError:
        print("⚠ PyTorchがインストールされていません")
        return False

def install_requirements():
    """必要なパッケージをインストール"""
    print("\n依存パッケージをインストール中...")
    
    requirements_file = Path(__file__).parent / "requirements.txt"
    if not requirements_file.exists():
        print("エラー: requirements.txtが見つかりません")
        sys.exit(1)
    
    try:
        # pipをアップグレード
        subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
        
        # 要件ファイルからインストール
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)])
        
        print("✓ 依存パッケージのインストールが完了しました")
        
    except subprocess.CalledProcessError as e:
        print(f"エラー: パッケージのインストールに失敗しました: {e}")
        sys.exit(1)

def create_directory_structure(base_dir: str) -> Dict[str, str]:
    """ディレクトリ構造を作成"""
    print(f"\nディレクトリ構造を作成中: {base_dir}")
    
    directories = {
        "base": base_dir,
        "inbox": os.path.join(base_dir, "workspace", "inbox"),
        "archive": os.path.join(base_dir, "workspace", "archive"),
        "db": os.path.join(base_dir, "db"),
        "logs": os.path.join(base_dir, "logs"),
        "models": os.path.join(base_dir, "models"),
        "config": os.path.join(base_dir, "config"),
        "temp": os.path.join(base_dir, "temp")
    }
    
    for name, path in directories.items():
        try:
            os.makedirs(path, exist_ok=True)
            print(f"✓ {name}: {path}")
        except Exception as e:
            print(f"エラー: ディレクトリの作成に失敗しました {path}: {e}")
            sys.exit(1)
    
    return directories

def create_config_file(config_path: str, directories: Dict[str, str]):
    """設定ファイルを作成"""
    print(f"\n設定ファイルを作成中: {config_path}")
    
    config_content = f"""# ImgMonopoly 設定ファイル
# このファイルでシステムの動作をカスタマイズできます

# 基本設定
inbox: "{directories['inbox']}"  # 入力フォルダのパス
archive: "{directories['archive']}"  # アーカイブフォルダのパス
batch_size: 5  # バッチ処理サイズ
model_name: "Qwen/Qwen2-VL-2B-Instruct"  # 使用するAIモデル
log_level: "INFO"  # ログレベル (DEBUG, INFO, WARNING, ERROR, CRITICAL)
max_workers: 1  # 並行処理ワーカー数

# サポートされる画像形式
supported_formats:
  - ".png"
  - ".jpg"
  - ".jpeg"
  - ".bmp"
  - ".gif"
  - ".tiff"

# データベース設定
database:
  path: "{os.path.join(directories['db'], 'index.sqlite')}"  # データベースファイルパス
  backup_enabled: true  # バックアップを有効にする
  backup_interval: 24  # バックアップ間隔（時間）

# 処理設定
processing:
  enable_text_extraction: true  # テキスト抽出を有効にする
  enable_classification: true  # 画像分類を有効にする
  confidence_threshold: 0.7  # 分類信頼度の閾値（0.0-1.0）
  max_tokens: 256  # AIモデルの最大トークン数

# ストレージ設定
storage:
  keep_original: false  # 元ファイルを保持する（falseの場合は移動）
  organize_by_date: true  # 日付別に整理する
  organize_by_category: true  # カテゴリ別に整理する
"""
    
    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_content)
        print("✓ 設定ファイルの作成が完了しました")
    except Exception as e:
        print(f"エラー: 設定ファイルの作成に失敗しました: {e}")
        sys.exit(1)

def create_startup_script(base_dir: str, python_path: str):
    """起動スクリプトを作成"""
    print(f"\n起動スクリプトを作成中...")
    
    # Windows用バッチファイル
    bat_content = f"""@echo off
echo ImgMonopoly を起動中...
cd /d "{base_dir}"
"{python_path}" main_improved.py %*
pause
"""
    
    # PowerShell用スクリプト
    ps1_content = f"""# ImgMonopoly 起動スクリプト
Write-Host "ImgMonopoly を起動中..." -ForegroundColor Green
Set-Location "{base_dir}"
& "{python_path}" main_improved.py $args
"""
    
    # Python用起動スクリプト
    py_content = f"""#!/usr/bin/env python3
import os
import sys
import subprocess

# ImgMonopoly ディレクトリに移動
os.chdir(r"{base_dir}")

# メインスクリプトを実行
subprocess.call([r"{python_path}", "main_improved.py"] + sys.argv[1:])
"""
    
    try:
        # バッチファイル
        bat_path = os.path.join(base_dir, "start.bat")
        with open(bat_path, 'w', encoding='utf-8') as f:
            f.write(bat_content)
        print(f"✓ Windowsバッチファイル: {bat_path}")
        
        # PowerShellスクリプト
        ps1_path = os.path.join(base_dir, "start.ps1")
        with open(ps1_path, 'w', encoding='utf-8') as f:
            f.write(ps1_content)
        print(f"✓ PowerShellスクリプト: {ps1_path}")
        
        # Python起動スクリプト
        py_path = os.path.join(base_dir, "start.py")
        with open(py_path, 'w', encoding='utf-8') as f:
            f.write(py_content)
        print(f"✓ Python起動スクリプト: {py_path}")
        
    except Exception as e:
        print(f"エラー: 起動スクリプトの作成に失敗しました: {e}")
        sys.exit(1)

def create_readme(base_dir: str):
    """READMEファイルを作成"""
    print(f"\nREADMEファイルを作成中...")
    
    readme_content = f"""# ImgMonopoly

AI駆動の画像資産管理システムが正常にインストールされました。

## ディレクトリ構造

{base_dir}
├── workspace/
│   ├── inbox/          # 処理待ち画像を配置
│   └── archive/        # 処理済み画像が保存
├── db/                 # データベースファイル
├── logs/               # ログファイル
├── models/             # AIモデルファイル
├── config.yaml         # 設定ファイル
├── main_improved.py    # メインプログラム
├── query_db.py         # データベースクエリツール
├── start.bat           # Windows起動スクリプト
├── start.ps1           # PowerShell起動スクリプト
└── start.py            # Python起動スクリプト

## 使用方法

### 1. 画像の準備
`workspace/inbox/`フォルダに整理したい画像ファイルを配置してください。

### 2. 処理の実行
以下のいずれかの方法で処理を開始します：

```bash
# 方法1: 直接Pythonで実行
python main_improved.py

# 方法2: 起動スクリプトを使用（Windows）
double-click start.bat

# 方法3: PowerShell
.\start.ps1

# 方法4: 特定のフォルダを指定
python main_improved.py C:\\path\\to\\your\\images
```

### 3. 結果の確認
処理が完了すると、画像は自動的にカテゴリ別に`workspace/archive/`に整理されます。

### 4. データベースのクエリ
画像のメタデータを検索できます：

```bash
# 画像を検索
python query_db.py db/index.sqlite --search "スクリーンショット"

# カテゴリ統計を表示
python query_db.py db/index.sqlite --categories

# 処理統計を表示
python query_db.py db/index.sqlite --stats

# データをJSON形式でエクスポート
python query_db.py db/index.sqlite --export results.json
```

## 設定のカスタマイズ

`config.yaml`ファイルを編集することで、以下の設定を変更できます：

- 入力・出力フォルダのパス
- 処理パラメータ
- ログレベル
- サポートされる画像形式
- データベース設定

## トラブルシューティング

### GPUメモリ不足の場合
`config.yaml`で`batch_size`を1に減らすか、CPUモードで実行してください。

### モデルのダウンロードに失敗した場合
インターネット接続を確認し、再度実行してください。初回実行時のみモデルがダウンロードされます。

### ログの確認
`logs/`フォルダに詳細なログが保存されています。

## サポート

問題が発生した場合は、ログファイルを確認してください。詳細なエラー情報が記録されています。
"""
    
    try:
        readme_path = os.path.join(base_dir, "README_SETUP.md")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print(f"✓ READMEファイル: {readme_path}")
    except Exception as e:
        print(f"エラー: READMEファイルの作成に失敗しました: {e}")

def main():
    """メインセットアップ関数"""
    print("=== ImgMonopoly セットアップ ===\n")
    
    # Pythonバージョンチェック
    check_python_version()
    
    # GPUサポートチェック
    has_gpu = check_gpu_support()
    
    # ベースディレクトリの選択
    print("\nインストールディレクトリを選択してください:")
    print("1. デフォルト (C:\\ImgMonopoly)")
    print("2. 現在のディレクトリ")
    print("3. カスタムパス")
    
    choice = input("選択 (1-3) [デフォルト: 1]: ").strip() or "1"
    
    if choice == "1":
        base_dir = "C:\\ImgMonopoly"
    elif choice == "2":
        base_dir = os.getcwd()
    elif choice == "3":
        base_dir = input("インストールパスを入力: ").strip()
        if not base_dir:
            print("エラー: パスが入力されていません")
            sys.exit(1)
    else:
        print("エラー: 無効な選択です")
        sys.exit(1)
    
    # 依存関係のインストール確認
    print(f"\n依存パッケージをインストールしますか？")
    install_deps = input("インストールしますか？ (y/n) [デフォルト: y]: ").strip().lower() or "y"
    
    if install_deps == "y":
        install_requirements()
    else:
        print("⚠ 依存パッケージのインストールをスキップしました")
        print("手動で以下を実行してください:")
        print(f"pip install -r {os.path.join(os.path.dirname(__file__), 'requirements.txt')}")
    
    # ディレクトリ構造の作成
    directories = create_directory_structure(base_dir)
    
    # 設定ファイルの作成
    config_path = os.path.join(base_dir, "config.yaml")
    create_config_file(config_path, directories)
    
    # 起動スクリプトの作成
    create_startup_script(base_dir, sys.executable)
    
    # READMEファイルの作成
    create_readme(base_dir)
    
    # セットアップ完了
    print(f"\n" + "="*50)
    print("✓ ImgMonopoly のセットアップが完了しました！")
    print(f"✓ インストール先: {base_dir}")
    print("\n次のステップ:")
    print("1. workspace/inbox/ に画像ファイルを配置")
    print("2. start.bat または start.py を実行")
    print("3. 処理が完了するまで待機")
    print("\n詳細は README_SETUP.md を参照してください")
    print("="*50)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nセットアップが中断されました")
        sys.exit(130)
    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
        sys.exit(1)