from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
FRONTEND_SRC = ROOT / "frontend" / "src"
FORBIDDEN_PATTERNS = (
    "JWT_SECRET",
    "DATABASE_URL",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "-----BEGIN PRIVATE KEY-----",
)


def test_disclaimer_banner_is_exact():
    source_files = [
        path.read_text(encoding="utf-8")
        for path in FRONTEND_SRC.rglob("*")
        if path.is_file()
    ]
    source = "\n".join(source_files)

    assert (
        "Prototype Only: Uses synthetic/de-identified data. "
        "Not for clinical diagnosis or medical decisions."
    ) in source


def test_frontend_source_contains_no_secret_names_or_credentials():
    source_files = [
        path
        for path in FRONTEND_SRC.rglob("*")
        if path.is_file() and path.suffix.lower() in {".js", ".jsx", ".ts", ".tsx"}
    ]

    for path in source_files:
        source = path.read_text(encoding="utf-8")
        for forbidden in FORBIDDEN_PATTERNS:
            assert forbidden not in source, f"{forbidden} found in {path}"
