import os
import tempfile
from typing import Final

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool

from flatten_pdf import compress_pdf_snapshot

MAX_FILE_SIZE_BYTES: Final[int] = 20 * 1024 * 1024  # 20MB
DEFAULT_DPI: Final[int] = 130
DEFAULT_QUALITY: Final[int] = 60
PDF_MIME_TYPE: Final[str] = "application/pdf"

app = FastAPI(
    title="PDF Compressor API",
    description="Upload a PDF and receive a compressed PDF snapshot version.",
    version="1.0.0",
)


def _safe_remove(path: str) -> None:
    """Best-effort file cleanup for background deletion."""
    try:
        if path and os.path.exists(path):
            os.remove(path)
    except OSError:
        # Ignore cleanup failures to avoid affecting response delivery.
        pass


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/compress-pdf/", tags=["compression"])
async def compress_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
) -> FileResponse:
    """
    Accept a PDF upload, compress it using the snapshot strategy, and return
    the compressed PDF as a downloadable file.
    """
    if file.content_type != PDF_MIME_TYPE:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Invalid file type. Only application/pdf is allowed.",
        )

    input_path = ""
    output_path = ""

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as input_tmp:
            input_path = input_tmp.name
            size_so_far = 0

            while True:
                chunk = await file.read(1024 * 1024)  # 1MB chunks
                if not chunk:
                    break
                size_so_far += len(chunk)
                if size_so_far > MAX_FILE_SIZE_BYTES:
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail="File too large. Maximum allowed size is 20MB.",
                    )
                input_tmp.write(chunk)

        if os.path.getsize(input_path) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Uploaded file is empty.",
            )

        # Validate the file signature to ensure it is a real PDF.
        with open(input_path, "rb") as candidate_pdf:
            if candidate_pdf.read(5) != b"%PDF-":
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid PDF content. File signature check failed.",
                )

        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as output_tmp:
            output_path = output_tmp.name

        # Run CPU-bound compression in a worker thread.
        await run_in_threadpool(
            compress_pdf_snapshot,
            input_path,
            output_path,
            DEFAULT_DPI,
            DEFAULT_QUALITY,
        )

        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Compression failed: output file was not generated.",
            )

        background_tasks.add_task(_safe_remove, input_path)
        background_tasks.add_task(_safe_remove, output_path)

        return FileResponse(
            path=output_path,
            media_type=PDF_MIME_TYPE,
            filename=f"compressed_{file.filename or 'document.pdf'}",
            background=background_tasks,
        )

    except HTTPException:
        _safe_remove(input_path)
        _safe_remove(output_path)
        raise
    except Exception as exc:
        _safe_remove(input_path)
        _safe_remove(output_path)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Compression failed: {str(exc)}",
        ) from exc
    finally:
        await file.close()
