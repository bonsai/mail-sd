#!/usr/bin/env python3
"""
ImgMonopoly データベースクエリユーティリティ

このスクリプトは、ImgMonopolyのデータベースに対してクエリを実行します。
"""

import sqlite3
import argparse
import json
from datetime import datetime
from typing import List, Dict, Any, Optional

def connect_db(db_path: str) -> sqlite3.Connection:
    """データベースに接続"""
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row  # 辞書形式で結果を取得
        return conn
    except sqlite3.Error as e:
        print(f"データベース接続エラー: {e}")
        raise

def search_images(db_path: str, query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """画像を検索"""
    try:
        with connect_db(db_path) as conn:
            cursor = conn.cursor()
            
            # 全文検索クエリ
            sql = """
                SELECT * FROM images 
                WHERE 
                    filename LIKE ? OR
                    category LIKE ? OR
                    tags LIKE ? OR
                    summary LIKE ?
                ORDER BY processed_date DESC
                LIMIT ?
            """
            
            search_pattern = f"%{query}%"
            cursor.execute(sql, (search_pattern, search_pattern, search_pattern, search_pattern, limit))
            
            results = []
            for row in cursor.fetchall():
                results.append(dict(row))
            
            return results
            
    except sqlite3.Error as e:
        print(f"検索エラー: {e}")
        return []

def list_categories(db_path: str) -> List[Dict[str, Any]]:
    """カテゴリ別の統計を取得"""
    try:
        with connect_db(db_path) as conn:
            cursor = conn.cursor()
            
            sql = """
                SELECT 
                    category,
                    COUNT(*) as count,
                    MIN(processed_date) as first_processed,
                    MAX(processed_date) as last_processed
                FROM images
                GROUP BY category
                ORDER BY count DESC
            """
            
            cursor.execute(sql)
            
            results = []
            for row in cursor.fetchall():
                results.append(dict(row))
            
            return results
            
    except sqlite3.Error as e:
        print(f"カテゴリ統計取得エラー: {e}")
        return []

def get_processing_stats(db_path: str, days: int = 30) -> Dict[str, Any]:
    """処理統計を取得"""
    try:
        with connect_db(db_path) as conn:
            cursor = conn.cursor()
            
            # 総画像数
            cursor.execute("SELECT COUNT(*) as total FROM images")
            total_images = cursor.fetchone()["total"]
            
            # 最近の処理数
            cursor.execute("""
                SELECT COUNT(*) as recent FROM images 
                WHERE processed_date >= datetime('now', '-{} days')
            """.format(days))
            recent_images = cursor.fetchone()["recent"]
            
            # エラー数
            cursor.execute("""
                SELECT COUNT(*) as errors FROM processing_log 
                WHERE status = 'error' AND timestamp >= datetime('now', '-{} days')
            """.format(days))
            error_count = cursor.fetchone()["errors"]
            
            # 平均処理時間（簡易的な計算）
            cursor.execute("""
                SELECT 
                    COUNT(*) as count,
                    MIN(processed_date) as start_date,
                    MAX(processed_date) as end_date
                FROM images
                WHERE processed_date >= datetime('now', '-{} days')
            """.format(days))
            
            stats = cursor.fetchone()
            avg_processing_time = None
            if stats["count"] > 0 and stats["start_date"] and stats["end_date"]:
                # 簡易的な平均処理時間（実際は各処理の時間を測定する必要あり）
                avg_processing_time = "計測中"
            
            return {
                "total_images": total_images,
                "recent_images": recent_images,
                "error_count": error_count,
                "avg_processing_time": avg_processing_time,
                "period_days": days
            }
            
    except sqlite3.Error as e:
        print(f"統計取得エラー: {e}")
        return {}

def export_to_json(db_path: str, output_path: str, category: Optional[str] = None):
    """データベースをJSON形式でエクスポート"""
    try:
        with connect_db(db_path) as conn:
            cursor = conn.cursor()
            
            if category:
                cursor.execute("SELECT * FROM images WHERE category = ? ORDER BY processed_date", (category,))
            else:
                cursor.execute("SELECT * FROM images ORDER BY processed_date")
            
            images = []
            for row in cursor.fetchall():
                images.append(dict(row))
            
            # 処理履歴も含める
            cursor.execute("SELECT * FROM processing_log ORDER BY timestamp")
            logs = []
            for row in cursor.fetchall():
                logs.append(dict(row))
            
            export_data = {
                "export_date": datetime.now().isoformat(),
                "total_images": len(images),
                "images": images,
                "processing_logs": logs
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            print(f"エクスポート完了: {len(images)}件の画像データを{output_path}に保存")
            
    except Exception as e:
        print(f"エクスポートエラー: {e}")
        raise

def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description="ImgMonopoly データベースクエリツール")
    parser.add_argument("db_path", help="データベースファイルのパス")
    parser.add_argument("--search", "-s", help="検索クエリ")
    parser.add_argument("--categories", "-c", action="store_true", help="カテゴリ統計を表示")
    parser.add_argument("--stats", action="store_true", help="処理統計を表示")
    parser.add_argument("--days", type=int, default=30, help="統計期間（日数）")
    parser.add_argument("--export", "-e", help="JSON形式でエクスポートするファイルパス")
    parser.add_argument("--category-filter", help="エクスポート時のカテゴリフィルタ")
    parser.add_argument("--limit", type=int, default=10, help="検索結果の上限")
    parser.add_argument("--format", choices=["table", "json"], default="table", help="出力形式")
    
    args = parser.parse_args()
    
    try:
        if args.search:
            results = search_images(args.db_path, args.search, args.limit)
            
            if args.format == "json":
                print(json.dumps(results, ensure_ascii=False, indent=2))
            else:
                if results:
                    print(f"検索結果: {len(results)}件")
                    print("-" * 80)
                    for result in results:
                        print(f"ファイル: {result['filename']}")
                        print(f"カテゴリ: {result['category']}")
                        print(f"タグ: {result['tags']}")
                        print(f"要約: {result['summary'][:100]}...")
                        print(f"処理日: {result['processed_date']}")
                        print("-" * 80)
                else:
                    print("検索結果が見つかりませんでした")
        
        elif args.categories:
            categories = list_categories(args.db_path)
            
            if args.format == "json":
                print(json.dumps(categories, ensure_ascii=False, indent=2))
            else:
                if categories:
                    print("カテゴリ統計:")
                    print("-" * 60)
                    print(f"{'カテゴリ':<15} {'件数':<10} {'初回処理':<20} {'最終処理':<20}")
                    print("-" * 60)
                    for cat in categories:
                        print(f"{cat['category']:<15} {cat['count']:<10} {cat['first_processed']:<20} {cat['last_processed']:<20}")
                else:
                    print("カテゴリデータが見つかりませんでした")
        
        elif args.stats:
            stats = get_processing_stats(args.db_path, args.days)
            
            if args.format == "json":
                print(json.dumps(stats, ensure_ascii=False, indent=2))
            else:
                print(f"処理統計（過去{args.days}日）:")
                print(f"総画像数: {stats.get('total_images', 0)}")
                print(f"最近の処理数: {stats.get('recent_images', 0)}")
                print(f"エラー数: {stats.get('error_count', 0)}")
                if stats.get('avg_processing_time'):
                    print(f"平均処理時間: {stats['avg_processing_time']}")
        
        elif args.export:
            export_to_json(args.db_path, args.export, args.category_filter)
        
        else:
            parser.print_help()
            
    except Exception as e:
        print(f"エラーが発生しました: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()