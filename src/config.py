import os
import tempfile

# Base directory is restricted to the current workspace
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

# Strictly define temp and cache directories
TEMP_DIR = os.path.join(BASE_DIR, 'workspace_temp')
CACHE_DIR = os.path.join(BASE_DIR, 'workspace_cache')
SESSIONS_DIR = os.path.join(CACHE_DIR, 'sessions')
VECTOR_DB_DIR = os.path.join(CACHE_DIR, 'vectordb')
PLAYWRIGHT_PROFILE_DIR = os.path.join(CACHE_DIR, 'playwright_profile')
DEPENDENCIES_DIR = os.path.join(BASE_DIR, 'dependencies')
TESSERACT_CMD = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
TESSERACT_CMD_WORKSPACE = os.path.join(DEPENDENCIES_DIR, 'tesseract', 'tesseract.exe')

# Runtime safety settings
AUTO_LOOP_MIN_INTERVAL_SECONDS = 2
AUTO_LOOP_MAX_INTERVAL_SECONDS = 60
AUTO_LOOP_DEFAULT_INTERVAL_SECONDS = 6

# Create them if they don't exist
os.makedirs(TEMP_DIR, exist_ok=True)
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(SESSIONS_DIR, exist_ok=True)
os.makedirs(VECTOR_DB_DIR, exist_ok=True)
os.makedirs(PLAYWRIGHT_PROFILE_DIR, exist_ok=True)
os.makedirs(DEPENDENCIES_DIR, exist_ok=True)

# Override system temp dir to ensure everything stays in B:\
tempfile.tempdir = TEMP_DIR
os.environ['TMP'] = TEMP_DIR
os.environ['TEMP'] = TEMP_DIR

# Set model cache directories (HuggingFace, etc.) to restricted workspace cache
os.environ['HF_HOME'] = CACHE_DIR
os.environ['TORCH_HOME'] = CACHE_DIR
os.environ['PLAYWRIGHT_BROWSERS_PATH'] = os.path.join(CACHE_DIR, 'playwright')
os.environ['SQLITE_TMPDIR'] = TEMP_DIR

# Local LM Studio Configuration
LM_STUDIO_URL = "http://localhost:1234/v1"
PRIMARY_MODEL = "google/gemma-4-e2b"
FAST_MODEL = "local-model"

# Voicebox Configuration (Local endpoint URL. Modify as per your local setup)
VOICEBOX_URL = "http://localhost:5000/tts" 

# Vision configurations
MAX_IMAGE_WIDTH = 1024
MAX_IMAGE_HEIGHT = 1024
LIVE_WATCH_DEFAULT_INTERVAL_MS = 1200

# Safety
PYAUTOGUI_FAILSAFE = True
