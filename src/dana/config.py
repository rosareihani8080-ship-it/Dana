from pathlib import Path

# ریشه‌ی پروژه: config.py در src/dana است، پس دو پوشه بالاتر
BASE_DIR = Path(__file__).resolve().parents[2]

# داده‌ها
DATA_DIR = BASE_DIR / "data"
TRAIN_PATH = DATA_DIR / "raw" / "train.json"
ARTICLES_PATH = DATA_DIR / "processed" / "articles_clean.json"
CHUNKS_PATH = DATA_DIR / "processed" / "all_chunks.json"
EMBEDDINGS_PATH = DATA_DIR / "processed" / "chunk_embeddings.npy"
EVAL_PATH = DATA_DIR / "eval" / "eval_sample_1000.json"

# دیتابیس برداری و نتایج
CHROMA_DIR = BASE_DIR / "chroma_db"
RESULTS_DIR = BASE_DIR / "evaluation" / "results"

# کلیدها
ENV_PATH = BASE_DIR / ".env"