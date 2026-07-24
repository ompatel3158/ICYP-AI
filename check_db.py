import sqlite3
import os

db_path = "workspace_cache/vectordb/semantic_memory.db"
os.makedirs("workspace_cache/vectordb", exist_ok=True)
conn = sqlite3.connect(db_path)
print("DB connected")
