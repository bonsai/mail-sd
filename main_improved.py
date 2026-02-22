#!/usr/bin/env python3
"""
ImgMonopoly - AI駆動画像資産管理システム

このスクリプトは、ローカル環境で動作する画像分類・管理システムです。
AIモデルを使用して画像の内容を理解し、自動的に分類・データベース化します。
"""

import os
import sys
import sqlite3
import shutil
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Tuple

# ローカルインポート
from utils import (
    init_logging, init_config, get_logger, get_config,
    PathManager, Logger, ConfigManager
)

try:
    import torch
    from PIL import Image
    from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
    from qwen_vl_utils import process_vision_info
except ImportError as e:
    print(f"必要なパッケージがインストールされていません: {e}")
    print("以下のコマンドでインストールしてください:")
    print("pip install -r requirements.txt")
    sys.exit(1)

class ImageProcessor:
    """画像処理クラス"""
    
    def __init__(self, model, processor, device: str, dtype):
        self.model = model
        self.processor = processor
        self.device = device
        self.dtype = dtype
        self.logger = get_logger()
    
    def analyze_image(self, image: Image.Image, prompt: str, max_tokens: int = 256) -> str:
        """画像を分析してテキストを生成"""
        try:
            messages = [{
                "role": "user",
                "content": [
                    {"type": "image", "image": image},
                    {"type": "text", "text": prompt}
                ],
            }]
            
            text = self.processor.apply_chat_template(
                messages, tokenize=False, add_generation_prompt=True
            )
            image_inputs, video_inputs = process_vision_info(messages)
            
            inputs = self.processor(
                text=[text], 
                images=image_inputs, 
                videos=video_inputs,
                padding=True, 
                return_tensors="pt"
            ).to(self.device)
            
            with torch.no_grad():
                generated_ids = self.model.generate(
                    **inputs, 
                    max_new_tokens=max_tokens,
                    do_sample=False,
                    temperature=0.1
                )
            
            generated_ids_trimmed = [
                out_ids[len(in_ids):] 
                for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
            ]
            
            result = self.processor.batch_decode(
                generated_ids_trimmed, 
                skip_special_tokens=True, 
                clean_up_tokenization_spaces=False
            )[0].strip()
            
            self.logger.debug(f"画像分析結果: {result[:100]}...")
            return result
            
        except Exception as e:
            self.logger.error(f"画像分析中にエラーが発生しました: {e}", exc_info=True)
            raise

class DatabaseManager:
    """データベース管理クラス"""
    
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.logger = get_logger()
        self.init_database()
    
    def init_database(self):
        """データベースを初期化"""
        try:
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # メインテーブル
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS images (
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
                    )
                ''')
                
                # 処理履歴テーブル
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS processing_log (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        image_hash TEXT,
                        action TEXT,
                        details TEXT,
                        timestamp TEXT,
                        status TEXT,
                        error_message TEXT,
                        FOREIGN KEY (image_hash) REFERENCES images(hash)
                    )
                ''')
                
                # インデックスの作成
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_category ON images(category)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_tags ON images(tags)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_processed_date ON images(processed_date)')
                cursor.execute('CREATE INDEX IF NOT EXISTS idx_image_hash ON processing_log(image_hash)')
                
                conn.commit()
                self.logger.info(f"データベースを初期化しました: {self.db_path}")
                
        except Exception as e:
            self.logger.error(f"データベース初期化中にエラーが発生しました: {e}", exc_info=True)
            raise
    
    def is_processed(self, image_hash: str) -> bool:
        """画像が既に処理済みかチェック"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT hash FROM images WHERE hash = ?", (image_hash,))
                return cursor.fetchone() is not None
        except Exception as e:
            self.logger.error(f"処理済みチェック中にエラーが発生しました: {e}", exc_info=True)
            return False
    
    def save_image_info(self, image_info: Dict) -> bool:
        """画像情報を保存"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO images 
                    (hash, path, filename, category, tags, summary, processed_date, 
                     file_size, image_width, image_height, created_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    image_info['hash'],
                    image_info['path'],
                    image_info['filename'],
                    image_info.get('category', 'Unknown'),
                    image_info.get('tags', ''),
                    image_info.get('summary', ''),
                    image_info['processed_date'],
                    image_info.get('file_size', 0),
                    image_info.get('width', 0),
                    image_info.get('height', 0),
                    image_info.get('created_date', '')
                ))
                conn.commit()
                return True
        except Exception as e:
            self.logger.error(f"画像情報の保存中にエラーが発生しました: {e}", exc_info=True)
            return False
    
    def log_processing(self, image_hash: str, action: str, status: str, 
                      details: str = "", error_message: str = ""):
        """処理履歴を記録"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO processing_log 
                    (image_hash, action, details, timestamp, status, error_message)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (image_hash, action, details, datetime.now().isoformat(), status, error_message))
                conn.commit()
        except Exception as e:
            self.logger.error(f"処理履歴の記録中にエラーが発生しました: {e}", exc_info=True)

class ImageClassifier:
    """画像分類クラス"""
    
    def __init__(self, image_processor: ImageProcessor):
        self.processor = image_processor
        self.logger = get_logger()
        self.config = get_config()
    
    def classify_image(self, image: Image.Image) -> Tuple[str, str, str]:
        """画像を分類してカテゴリ、タグ、要約を返す"""
        try:
            # Step 1: 基本的な分類
            prompt_l1 = (
                "この画像を分析して以下の情報を提供してください:\n"
                "1. 画像の種類（スクリーンショット/写真/イラスト/グラフ/その他）\n"
                "2. テキストが含まれているか（はい/いいえ）\n"
                "3. 主要な色（3色程度）\n"
                "4. 全体の印象（ビジネス/カジュアル/技術的/その他）\n"
                "形式: 種類:[種類], テキスト:[はい/いいえ], 色:[色], 印象:[印象]"
            )
            
            result_l1 = self.processor.analyze_image(image, prompt_l1, max_tokens=128)
            self.logger.debug(f"初回分類結果: {result_l1}")
            
            # 結果を解析
            category = self._extract_category(result_l1)
            has_text = "Yes" if "はい" in result_l1 or "Yes" in result_l1 else "No"
            
            # Step 2: 詳細分析（必要な場合）
            summary = ""
            tags = f"{category}"
            
            if category == "Screenshot" or has_text == "Yes":
                prompt_l2 = (
                    "この画像の内容を詳細に分析してください:\n"
                    "1. 含まれている主要なテキスト（日本語と英語）\n"
                    "2. 画面や写真の具体的な内容・用途\n"
                    "3. 技術的な情報や数値\n"
                    "4. 検索に有用そうなキーワード（5-10個）\n"
                    "形式: テキスト:[内容], 用途:[用途], 技術情報:[情報], キーワード:[キーワード]"
                )
                
                result_l2 = self.processor.analyze_image(image, prompt_l2, max_tokens=256)
                summary = result_l2.replace("\n", " ").strip()
                tags += f", {self._extract_keywords(result_l2)}"
                
                self.logger.debug(f"詳細分析結果: {summary[:100]}...")
            else:
                summary = f"{category} - 詳細分析不要"
            
            return category, tags, summary
            
        except Exception as e:
            self.logger.error(f"画像分類中にエラーが発生しました: {e}", exc_info=True)
            return "Unknown", "Unknown", f"分類エラー: {str(e)}"
    
    def _extract_category(self, classification_result: str) -> str:
        """分類結果からカテゴリを抽出"""
        result_lower = classification_result.lower()
        
        if "スクリーンショット" in result_lower or "screenshot" in result_lower:
            return "Screenshot"
        elif "写真" in result_lower or "photo" in result_lower:
            return "Photo"
        elif "イラスト" in result_lower or "illustration" in result_lower:
            return "Illustration"
        elif "グラフ" in result_lower or "graph" in result_lower or "chart" in result_lower:
            return "Graph"
        else:
            return "Other"
    
    def _extract_keywords(self, analysis_result: str) -> str:
        """分析結果からキーワードを抽出"""
        # 簡易的なキーワード抽出
        keywords = []
        
        # キーワードセクションを探す
        if "キーワード:" in analysis_result:
            keyword_section = analysis_result.split("キーワード:")[-1].strip()
            # カンマやスペースで分割
            potential_keywords = keyword_section.replace(",", " ").split()
            keywords = [kw.strip() for kw in potential_keywords if len(kw.strip()) > 2][:5]
        
        return ", ".join(keywords) if keywords else ""

class ImgMonopoly:
    """メインアプリケーションクラス"""
    
    def __init__(self, config_path: Optional[str] = None):
        """アプリケーションを初期化"""
        try:
            # 設定ファイルパスの決定
            if config_path is None:
                base_dir = os.path.dirname(os.path.abspath(__file__))
                config_path = os.path.join(base_dir, "config.yaml")
            
            # ロギングと設定の初期化
            self.logger = init_logging()
            self.config = init_config(config_path)
            
            self.logger.info("ImgMonopoly を初期化中...")
            
            # デバイスとデータ型の設定
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.dtype = torch.float16 if self.device == "cuda" else torch.float32
            
            self.logger.info(f"デバイス: {self.device}, データ型: {self.dtype}")
            
            # AIモデルの初期化
            self._init_model()
            
            # データベースの初期化
            db_path = self.config.get("database.path") or os.path.join(
                os.path.dirname(config_path), "db", "index.sqlite"
            )
            self.db_manager = DatabaseManager(db_path)
            
            # 画像処理コンポーネントの初期化
            self.image_processor = ImageProcessor(self.model, self.processor, self.device, self.dtype)
            self.classifier = ImageClassifier(self.image_processor)
            
            self.logger.info("ImgMonopoly の初期化が完了しました")
            
        except Exception as e:
            if hasattr(self, 'logger'):
                self.logger.critical(f"初期化中に致命的なエラーが発生しました: {e}", exc_info=True)
            else:
                print(f"初期化中に致命的なエラーが発生しました: {e}")
            raise
    
    def _init_model(self):
        """AIモデルを初期化"""
        try:
            model_name = self.config.get("model_name", "Qwen/Qwen2-VL-2B-Instruct")
            self.logger.info(f"AIモデルを読み込んでいます: {model_name}")
            
            self.model = Qwen2VLForConditionalGeneration.from_pretrained(
                model_name,
                torch_dtype=self.dtype,
                device_map="auto",
                trust_remote_code=True
            )
            
            self.processor = AutoProcessor.from_pretrained(
                model_name,
                trust_remote_code=True
            )
            
            self.logger.info("AIモデルの読み込みが完了しました")
            
        except Exception as e:
            self.logger.error(f"AIモデルの初期化中にエラーが発生しました: {e}", exc_info=True)
            raise RuntimeError(f"AIモデルの初期化に失敗しました: {e}")
    
    def process_folder(self, target_folder: str) -> Dict[str, int]:
        """フォルダ内の画像を処理"""
        try:
            self.logger.info(f"フォルダの処理を開始します: {target_folder}")
            
            if not os.path.exists(target_folder):
                raise FileNotFoundError(f"フォルダが見つかりません: {target_folder}")
            
            # サポートされている画像形式
            supported_formats = self.config.get("supported_formats", [".png", ".jpg", ".jpeg"])
            
            # 画像ファイルを検索
            image_files = []
            for ext in supported_formats:
                image_files.extend(Path(target_folder).glob(f"*{ext}"))
                image_files.extend(Path(target_folder).glob(f"*{ext.upper()}"))
            
            self.logger.info(f"処理対象の画像ファイル数: {len(image_files)}")
            
            if not image_files:
                self.logger.warning("処理対象の画像ファイルが見つかりませんでした")
                return {"total": 0, "processed": 0, "skipped": 0, "errors": 0}
            
            # 処理結果の統計
            stats = {"total": len(image_files), "processed": 0, "skipped": 0, "errors": 0}
            
            for image_path in image_files:
                try:
                    result = self._process_single_image(image_path)
                    
                    if result == "processed":
                        stats["processed"] += 1
                    elif result == "skipped":
                        stats["skipped"] += 1
                    elif result == "error":
                        stats["errors"] += 1
                        
                except Exception as e:
                    self.logger.error(f"画像処理中にエラーが発生しました: {image_path} - {e}")
                    stats["errors"] += 1
            
            self.logger.info(f"フォルダの処理が完了しました: {stats}")
            return stats
            
        except Exception as e:
            self.logger.error(f"フォルダ処理中にエラーが発生しました: {e}", exc_info=True)
            raise
    
    def _process_single_image(self, image_path: Path) -> str:
        """単一の画像を処理"""
        try:
            filename = image_path.name
            self.logger.info(f"画像を処理中: {filename}")
            
            # ファイルハッシュを計算
            file_hash = PathManager.get_file_hash(str(image_path))
            
            # 重複チェック
            if self.db_manager.is_processed(file_hash):
                self.logger.info(f"スキップ（処理済み）: {filename}")
                self.db_manager.log_processing(
                    file_hash, "duplicate_check", "skipped", 
                    f"ファイルは既に処理済みです: {filename}"
                )
                return "skipped"
            
            # 画像を開く
            with Image.open(image_path) as img:
                img = img.convert("RGB")
                
                # 画像情報を収集
                image_info = {
                    "hash": file_hash,
                    "path": str(image_path),
                    "filename": filename,
                    "file_size": image_path.stat().st_size,
                    "width": img.width,
                    "height": img.height,
                    "created_date": datetime.fromtimestamp(image_path.stat().st_ctime).isoformat(),
                    "processed_date": datetime.now().isoformat()
                }
                
                # 画像を分類
                self.logger.debug(f"画像分類を開始: {filename}")
                category, tags, summary = self.classifier.classify_image(img)
                
                image_info.update({
                    "category": category,
                    "tags": tags,
                    "summary": summary
                })
                
                self.logger.info(f"分類結果: {filename} -> {category}")
                
                # データベースに保存
                if self.db_manager.save_image_info(image_info):
                    self.logger.info(f"データベースに保存完了: {filename}")
                    
                    # ファイルをアーカイブ
                    self._archive_image(image_path, category)
                    
                    # 処理履歴を記録
                    self.db_manager.log_processing(
                        file_hash, "classification", "success",
                        f"カテゴリ: {category}, タグ: {tags[:50]}..."
                    )
                    
                    return "processed"
                else:
                    self.logger.error(f"データベース保存失敗: {filename}")
                    return "error"
                
        except Exception as e:
            self.logger.error(f"画像処理エラー: {image_path} - {e}", exc_info=True)
            
            # エラー履歴を記録
            try:
                file_hash = PathManager.get_file_hash(str(image_path))
                self.db_manager.log_processing(
                    file_hash, "classification", "error", "", str(e)
                )
            except:
                pass
                
            return "error"
    
    def _archive_image(self, image_path: Path, category: str):
        """画像をアーカイブフォルダに移動"""
        try:
            archive_base = self.config.get("archive")
            if not archive_base:
                self.logger.warning("アーカイブパスが設定されていません")
                return
            
            # カテゴリ別のディレクトリを作成
            archive_dir = os.path.join(archive_base, category)
            PathManager.ensure_directory(archive_dir)
            
            # ファイルを移動
            dest_path = os.path.join(archive_dir, image_path.name)
            
            # 同名ファイルが存在する場合はリネーム
            counter = 1
            original_dest = dest_path
            while os.path.exists(dest_path):
                name, ext = os.path.splitext(original_dest)
                dest_path = f"{name}_{counter:03d}{ext}"
                counter += 1
            
            shutil.move(str(image_path), dest_path)
            self.logger.info(f"ファイルをアーカイブ: {image_path.name} -> {dest_path}")
            
        except Exception as e:
            self.logger.error(f"ファイルアーカイブ中にエラーが発生しました: {e}", exc_info=True)
            raise

def main():
    """メイン関数"""
    try:
        # コマンドライン引数の処理
        if len(sys.argv) > 1:
            target_folder = sys.argv[1]
        else:
            # デフォルトのフォルダを使用
            config = ConfigManager("config.yaml")
            target_folder = config.get("inbox", "")
            if not target_folder:
                print("処理対象フォルダが指定されていません")
                print("使用方法: python main.py <フォルダパス>")
                sys.exit(1)
        
        # アプリケーションの初期化
        app = ImgMonopoly()
        
        # フォルダの処理
        stats = app.process_folder(target_folder)
        
        # 結果の表示
        print(f"\n処理完了:")
        print(f"総ファイル数: {stats['total']}")
        print(f"処理済み: {stats['processed']}")
        print(f"スキップ: {stats['skipped']}")
        print(f"エラー: {stats['errors']}")
        
        sys.exit(0 if stats['errors'] == 0 else 1)
        
    except KeyboardInterrupt:
        print("\n処理が中断されました")
        sys.exit(130)
    except Exception as e:
        print(f"致命的なエラーが発生しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()