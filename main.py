import os
import sys
import sqlite3
import hashlib
import shutil
import yaml
import torch
from datetime import datetime
from PIL import Image
from transformers import Qwen2VLForConditionalGeneration, AutoProcessor
from qwen_vl_utils import process_vision_info

# --- 設定 ---
BASE_DIR = r"C:\ImgMonopoly"
CONFIG_PATH = os.path.join(BASE_DIR, "config.yaml")
DB_PATH = os.path.join(BASE_DIR, "db", "index.sqlite")
MODEL_NAME = "Qwen/Qwen2-VL-2B-Instruct"  # 初回自動 DL、または models フォルダを参照

class ImageMonopoly:
    def __init__(self):
        self.config = self.load_config()
        self.init_db()
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.float16 if self.device == "cuda" else torch.float32
        
        print(f"[{datetime.now()}] モデル読み込み中... ({self.device})")
        # モデルのキャッシュを C:\ImgMonopoly\models に固定可能 (TRANSFORMERS_CACHE 環境変数など)
        self.model = Qwen2VLForConditionalGeneration.from_pretrained(
            MODEL_NAME, 
            torch_dtype=self.dtype, 
            device_map="auto"
        )
        self.processor = AutoProcessor.from_pretrained(MODEL_NAME)
        print("システム起動完了")

    def load_config(self):
        if not os.path.exists(CONFIG_PATH):
            # 初期設定生成
            default = {
                "inbox": os.path.join(BASE_DIR, "workspace", "inbox"),
                "archive": os.path.join(BASE_DIR, "workspace", "archive"),
                "batch_size": 5
            }
            os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
            with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
                yaml.dump(default, f)
            return default
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

    def init_db(self):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS images
                     (hash TEXT PRIMARY KEY, path TEXT, category TEXT, 
                      tags TEXT, summary TEXT, processed_date TEXT)''')
        conn.commit()
        conn.close()

    def get_hash(self, filepath):
        with open(filepath, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    def is_processed(self, img_hash):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT hash FROM images WHERE hash=?", (img_hash,))
        data = c.fetchone()
        conn.close()
        return data is not None

    def infer(self, image, prompt, max_tokens=256):
        """共通推論エンジン"""
        messages = [{
            "role": "user",
            "content": [
                {"type": "image", "image": image},
                {"type": "text", "text": prompt}
            ],
        }]
        text = self.processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        image_inputs, video_inputs = process_vision_info(messages)
        inputs = self.processor(
            text=[text], images=image_inputs, videos=video_inputs,
            padding=True, return_tensors="pt",
        ).to(self.device)
        
        generated_ids = self.model.generate(**inputs, max_new_tokens=max_tokens)
        generated_ids_trimmed = [
            out_ids[len(in_ids) :] for in_ids, out_ids in zip(inputs.input_ids, generated_ids)
        ]
        return self.processor.batch_decode(
            generated_ids_trimmed, skip_special_tokens=True, clean_up_tokenization_spaces=False
        )[0].strip()

    def process_folder(self, target_folder):
        """フォルダ単位で処理を実行"""
        if not os.path.exists(target_folder):
            print(f"フォルダが見つかりません：{target_folder}")
            return

        files = [f for f in os.listdir(target_folder) if f.lower().endswith(('.png', '.jpg', '.jpeg'))]
        print(f"処理対象：{len(files)} 件")

        for filename in files:
            filepath = os.path.join(target_folder, filename)
            img_hash = self.get_hash(filepath)
            
            # --- Step 1: 軽 (重複チェック) ---
            if self.is_processed(img_hash):
                print(f"[SKIP] {filename} (処理済み)")
                continue
            
            try:
                image = Image.open(filepath).convert("RGB")
                
                # --- Step 2: 中 (分類判定) ---
                # 軽いプロンプトでスクショか写真か、テキストがあるかだけ聞く
                prompt_l1 = "この画像は「スクリーンショット」「写真」「その他」のどれか？また、テキストが含まれているか？出力形式：カテゴリ：[値], テキスト有無：[Yes/No]"
                res_l1 = self.infer(image, prompt_l1, max_tokens=64)
                
                category = "Unknown"
                has_text = "No"
                if "スクリーンショット" in res_l1:
                    category = "Screenshot"
                elif "写真" in res_l1:
                    category = "Photo"
                
                if "Yes" in res_l1:
                    has_text = "Yes"

                # --- Step 3: 重 (詳細解析) ---
                # スクリーンショット、またはテキストありの写真だけ深く解析
                summary = ""
                tags = ""
                if category == "Screenshot" or (category == "Photo" and has_text == "Yes"):
                    prompt_l2 = (
                        "この画像から以下の情報を抽出して JSON 風に簡潔に出力してください。\n"
                        "1. 主要なテキスト内容\n2. 画面の用途または写真の内容\n3. 日付や数値などの固有情報\n"
                        "検索タグになりそうな単語を 5 個挙げてください。"
                    )
                    res_l2 = self.infer(image, prompt_l2, max_tokens=256)
                    summary = res_l2.replace("\n", " ")
                    # 簡易的にタグ抽出（実際は LLM に JSON で返させるのが良い）
                    tags = f"{category}, {has_text}"
                else:
                    summary = "詳細解析不要"
                    tags = f"{category}"

                # --- データベース登録 ---
                conn = sqlite3.connect(DB_PATH)
                c = conn.cursor()
                c.execute("INSERT OR REPLACE INTO images VALUES (?, ?, ?, ?, ?, ?)",
                          (img_hash, filepath, category, tags, summary, datetime.now().isoformat()))
                conn.commit()
                conn.close()

                # --- フォルダ整理 (アーカイブ) ---
                # 元のフォルダに残さず、管理フォルダへ移動させる例
                dest_dir = os.path.join(self.config["archive"], category)
                os.makedirs(dest_dir, exist_ok=True)
                shutil.move(filepath, os.path.join(dest_dir, filename))

                print(f"[OK] {filename} -> {category}")

            except Exception as e:
                print(f"[ERROR] {filename}: {str(e)}")

if __name__ == "__main__":
    # 使用例：python main.py C:\ImgMonopoly\workspace\inbox
    target = sys.argv[1] if len(sys.argv) > 1 else r"C:\ImgMonopoly\workspace\inbox"
    app = ImageMonopoly()
    app.process_folder(target)