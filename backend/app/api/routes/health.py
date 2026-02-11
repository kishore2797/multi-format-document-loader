from __future__ import annotations

import time
import tempfile
from pathlib import Path

from fastapi import APIRouter

from app.models.schemas import DiagnosticsResponse, HealthResponse
from app.parsers.registry import default_registry

router = APIRouter(prefix="/health", tags=["Health"])


@router.get("", response_model=HealthResponse)
async def health_check():
    """Check system health and parser availability."""
    parser_info = default_registry.parser_info()

    # Check library versions
    versions = {}
    try:
        import PyPDF2
        versions["PyPDF2"] = PyPDF2.__version__
    except Exception:
        versions["PyPDF2"] = "unavailable"

    try:
        import docx
        versions["python-docx"] = getattr(docx, "__version__", "installed")
    except Exception:
        versions["python-docx"] = "unavailable"

    try:
        import markdown_it
        versions["markdown-it-py"] = getattr(markdown_it, "__version__", "installed")
    except Exception:
        versions["markdown-it-py"] = "unavailable"

    try:
        import chardet
        versions["chardet"] = chardet.__version__
    except Exception:
        versions["chardet"] = "unavailable"

    for ext, info in parser_info.items():
        info["library_versions"] = versions

    return HealthResponse(
        status="healthy",
        parsers=parser_info,
        supported_formats=default_registry.supported_extensions(),
    )


@router.get("/diagnostics", response_model=DiagnosticsResponse)
async def diagnostics():
    """Run diagnostic test parses for each format."""
    benchmarks = {}
    parser_status = {}

    # Test TXT parser
    try:
        start = time.time()
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False, mode="w") as f:
            f.write("Hello world. This is a test document.\n\nSecond paragraph here.")
            f.flush()
            parser = default_registry.get_parser(Path(f.name))
            result = parser.parse(Path(f.name))
        elapsed = (time.time() - start) * 1000
        benchmarks["txt"] = round(elapsed, 2)
        parser_status[".txt"] = {"status": "ok", "test_result": "passed"}
        Path(f.name).unlink(missing_ok=True)
    except Exception as e:
        parser_status[".txt"] = {"status": "error", "test_result": str(e)}
        benchmarks["txt"] = -1

    # Test MD parser
    try:
        start = time.time()
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False, mode="w") as f:
            f.write("# Test Heading\n\nSome **bold** text.\n\n## Sub heading\n\nMore content.")
            f.flush()
            parser = default_registry.get_parser(Path(f.name))
            result = parser.parse(Path(f.name))
        elapsed = (time.time() - start) * 1000
        benchmarks["md"] = round(elapsed, 2)
        parser_status[".md"] = {"status": "ok", "test_result": "passed"}
        Path(f.name).unlink(missing_ok=True)
    except Exception as e:
        parser_status[".md"] = {"status": "error", "test_result": str(e)}
        benchmarks["md"] = -1

    # PDF and DOCX require actual files, so just check parser availability
    for ext in [".pdf", ".docx"]:
        parser = default_registry.get_parser_by_extension(ext)
        if parser:
            parser_status[ext] = {"status": "available", "test_result": "parser registered"}
            benchmarks[ext.lstrip(".")] = 0
        else:
            parser_status[ext] = {"status": "unavailable", "test_result": "no parser"}
            benchmarks[ext.lstrip(".")] = -1

    all_ok = all(v.get("status") in ("ok", "available") for v in parser_status.values())

    return DiagnosticsResponse(
        status="healthy" if all_ok else "degraded",
        parsers=parser_status,
        benchmarks=benchmarks,
    )
