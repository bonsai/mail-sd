import logging
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

class Logger:
    """統合ロギングシステム"""
    
    def __init__(self, name: str = "ImgMonopoly", log_dir: Optional[str] = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # ログディレクトリの設定
        if log_dir is None:
            log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
        
        os.makedirs(log_dir, exist_ok=True)
        
        # ログファイル名にタイムスタンプを含める
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(log_dir, f"{name}_{timestamp}.log")
        
        # フォーマッタの設定
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # ファイルハンドラ
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # コンソールハンドラ
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # ハンドラを追加
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def debug(self, message: str):
        self.logger.debug(message)
    
    def info(self, message: str):
        self.logger.info(message)
    
    def warning(self, message: str):
        self.logger.warning(message)
    
    def error(self, message: str, exc_info: bool = False):
        self.logger.error(message, exc_info=exc_info)
    
    def critical(self, message: str, exc_info: bool = False):
        self.logger.critical(message, exc_info=exc_info)

class ConfigManager:
    """設定管理システム"""
    
    DEFAULT_CONFIG = {
        "inbox": "",
        "archive": "",
        "batch_size": 5,
        "model_name": "Qwen/Qwen2-VL-2B-Instruct",
        "log_level": "INFO",
        "max_workers": 1,
        "supported_formats": [".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff"],
        "database": {
            "path": "",
            "backup_enabled": True,
            "backup_interval": 24  # hours
        },
        "processing": {
            "enable_text_extraction": True,
            "enable_classification": True,
            "confidence_threshold": 0.7,
            "max_tokens": 256
        },
        "storage": {
            "keep_original": False,
            "organize_by_date": True,
            "organize_by_category": True
        }
    }
    
    def __init__(self, config_path: str):
        self.config_path = config_path
        self.config = self.DEFAULT_CONFIG.copy()
        self.load_config()
    
    def load_config(self):
        """設定ファイルを読み込む"""
        try:
            if os.path.exists(self.config_path):
                import yaml
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    user_config = yaml.safe_load(f) or {}
                    self._merge_config(self.config, user_config)
            else:
                self.create_default_config()
            
            self.validate_config()
            
        except Exception as e:
            raise RuntimeError(f"設定ファイルの読み込みに失敗しました: {e}")
    
    def _merge_config(self, default: Dict, user: Dict):
        """設定を再帰的にマージ"""
        for key, value in user.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                self._merge_config(default[key], value)
            else:
                default[key] = value
    
    def create_default_config(self):
        """デフォルト設定ファイルを作成"""
        base_dir = os.path.dirname(os.path.dirname(self.config_path))
        
        # デフォルトパスの設定
        self.config["inbox"] = os.path.join(base_dir, "workspace", "inbox")
        self.config["archive"] = os.path.join(base_dir, "workspace", "archive")
        self.config["database"]["path"] = os.path.join(base_dir, "db", "index.sqlite")
        
        # 設定ファイルを保存
        self.save_config()
    
    def save_config(self):
        """設定をファイルに保存"""
        try:
            os.makedirs(os.path.dirname(self.config_path), exist_ok=True)
            import yaml
            with open(self.config_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)
        except Exception as e:
            raise RuntimeError(f"設定ファイルの保存に失敗しました: {e}")
    
    def validate_config(self):
        """設定値を検証"""
        errors = []
        
        # バッチサイズの検証
        if not isinstance(self.config["batch_size"], int) or self.config["batch_size"] < 1:
            errors.append("batch_size must be a positive integer")
        
        # パスの検証
        required_paths = ["inbox", "archive"]
        for path_key in required_paths:
            if not self.config[path_key]:
                errors.append(f"{path_key} path is required")
        
        # 処理設定の検証
        processing = self.config.get("processing", {})
        if not isinstance(processing.get("confidence_threshold", 0), (int, float)):
            errors.append("confidence_threshold must be a number")
        elif not 0 <= processing.get("confidence_threshold", 1) <= 1:
            errors.append("confidence_threshold must be between 0 and 1")
        
        if errors:
            raise ValueError(f"設定検証エラー: {'; '.join(errors)}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """設定値を取得"""
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except KeyError:
            return default
    
    def set(self, key: str, value: Any):
        """設定値を設定"""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def get_all(self) -> Dict[str, Any]:
        """全設定を取得"""
        return self.config.copy()

class PathManager:
    """パス管理ユーティリティ"""
    
    @staticmethod
    def ensure_directory(path: str) -> bool:
        """ディレクトリが存在することを保証"""
        try:
            os.makedirs(path, exist_ok=True)
            return True
        except Exception as e:
            raise RuntimeError(f"ディレクトリの作成に失敗しました: {path} - {e}")
    
    @staticmethod
    def is_safe_path(path: str, base_path: str) -> bool:
        """パスが安全かどうかを確認（ディレクトリトラバーサル対策）"""
        try:
            abs_path = os.path.abspath(path)
            abs_base = os.path.abspath(base_path)
            return abs_path.startswith(abs_base)
        except Exception:
            return False
    
    @staticmethod
    def get_file_hash(filepath: str, algorithm: str = "sha256") -> str:
        """ファイルのハッシュ値を計算"""
        try:
            import hashlib
            hash_obj = hashlib.new(algorithm)
            with open(filepath, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception as e:
            raise RuntimeError(f"ファイルハッシュの計算に失敗しました: {filepath} - {e}")

# グローバルインスタンス
logger = None
config_manager = None

def init_logging(log_dir: Optional[str] = None) -> Logger:
    """ロギングシステムを初期化"""
    global logger
    logger = Logger(log_dir=log_dir)
    return logger

def init_config(config_path: str) -> ConfigManager:
    """設定管理システムを初期化"""
    global config_manager
    config_manager = ConfigManager(config_path)
    return config_manager

def get_logger() -> Logger:
    """ロガーを取得"""
    if logger is None:
        raise RuntimeError("ロギングシステムが初期化されていません")
    return logger

def get_config() -> ConfigManager:
    """設定マネージャーを取得"""
    if config_manager is None:
        raise RuntimeError("設定管理システムが初期化されていません")
    return config_manager