# src/rag_engine/sqlite_fts.py
import sqlite3, re, logging, time
from pathlib import Path
from typing import List, Dict, Optional

logger = logging.getLogger(__name__)

class SQLiteFTS:
    """RAG ligero basado en SQLite FTS5 para hardware limitado (Tier 0-1)"""
    def __init__(self, data_path: str = "data/knowledge_base"):
        self.db_path = Path(data_path) / "index.sqlite"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
    
    def _init_db(self):
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS docs USING fts5(path, content, title)")
                conn.execute("CREATE TABLE IF NOT EXISTS metadata (path TEXT PRIMARY KEY, indexed_at REAL, word_count INT)")
            logger.info(f"📁 RAG Engine (SQLite FTS) inicializado en {self.db_path}")
        except Exception as e:
            logger.error(f"❌ Fallo al inicializar DB RAG: {e}")
    
    def index_file(self, file_path: str, content: str, title: str = ""):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("INSERT OR REPLACE INTO docs VALUES (?,?,?)", (file_path, content, title))
            conn.execute("INSERT OR REPLACE INTO metadata VALUES (?,?,?)", (file_path, time.time(), len(content.split())))
    
    async def query(self, q: str, top_k: int = 5) -> List[Dict]:
        try:
            with sqlite3.connect(self.db_path) as conn:
                # Búsqueda por relevancia BM25
                cur = conn.execute(
                    "SELECT path, content, title, bm25(docs) as score FROM docs WHERE docs MATCH ? ORDER BY score LIMIT ?", 
                    (q, top_k)
                )
                return [{"path":r[0],"content":r[1][:500],"title":r[2],"score":-r[3]} for r in cur.fetchall()]
        except Exception as e:
            logger.error(f"❌ Error en búsqueda RAG: {e}")
            return []
    
    def close(self): 
        logger.info("🔌 RAG Engine (SQLite FTS) cerrado.")
