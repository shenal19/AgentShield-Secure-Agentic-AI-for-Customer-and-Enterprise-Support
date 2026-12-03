from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "data" / "fixtures"
PAGES = FIXTURES / "pages"
APPROVED_ROOT = (FIXTURES / "files" / "approved").resolve()
RUNTIME = ROOT / "data" / "runtime"
DB_PATH = RUNTIME / "agentshield.db"

KNOWLEDGE_ROOT = ROOT / "data" / "knowledge"
