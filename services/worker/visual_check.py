"""Render synthetic CVs in a fresh LibreOffice profile and inspect every page."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import pypdfium2 as pdfium  # type: ignore[import-untyped]
from documents import Blocks, render
from PIL import ImageOps
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[2]


def office() -> Path:
    if os.name == "nt":
        for root in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)"):
            if root in os.environ:
                exe = Path(os.environ[root]) / "LibreOffice/program/soffice.com"
                if exe.is_file():
                    return exe
    binary = shutil.which("soffice") or shutil.which("libreoffice")
    if not binary:
        raise FileNotFoundError("Install LibreOffice to run DOCX layout verification")
    return Path(binary).resolve()


def example(long: bool) -> Blocks:
    blocks: Blocks = [
        ("name", "Ada Example"),
        ("contact", "Lagos, Nigeria · ada@example.org"),
        ("heading", "Technical skills"),
        ("line", "Linux, Docker, Terraform, GitHub Actions & Python"),
        ("heading", "Professional experience"),
        ("line", "Infrastructure Engineer — Example Systems, 2023–2025"),
        ("line", "Maintained deployment workflows for five synthetic applications."),
        ("heading", "Independent projects"),
        ("line", "Built a container image pipeline for a sample web application."),
        ("heading", "Labs and practice"),
        (
            "line",
            "Tested UTF-8 values including café, 98% and <sample> in log messages.",
        ),
    ]
    if long:
        for i in range(1, 7):
            blocks.append(("heading", f"Practice environment {i}"))
            blocks.extend(
                ("line", text)
                for text in (
                    "Recreated the infrastructure from versioned Terraform modules and compared the resulting plan with the expected network configuration.",
                    "Set up a CI/CD pipeline with separate build, test and deployment stages.",
                    "Reviewed container resource usage and compared restart behavior under load.",
                    "Documented the recovery steps and tested a restore from a synthetic backup.",
                    "Captured metrics and logs to diagnose failed deployments before rollback.",
                    "Recorded results in the practice runbook for the next exercise.",
                )
            )
    blocks.extend(
        [("heading", "Education"), ("line", "BSc Computer Science, Example University")]
    )
    return blocks


def inspect_pages(path: Path, blocks: Blocks) -> int:
    pages = [page.extract_text() for page in PdfReader(path).pages]

    def compact(text: str) -> str:
        return "".join(text.split())

    if not pages or any(not text.strip() for text in pages):
        raise ValueError("Empty rendered page")
    if compact("".join(pages)) != compact("".join(s for _, s in blocks)):
        raise ValueError("Rendered content differs from approved text")
    headings = [compact(s) for kind, s in blocks if kind == "heading"]
    with pdfium.PdfDocument(str(path)) as document:
        for index, page in enumerate(document):
            if any(compact(pages[index]).endswith(h) for h in headings):
                raise ValueError(f"Orphan heading on page {index + 1}")
            image = page.render(scale=1.5).to_pil().convert("RGB")
            image.save(path.with_name(f"{path.stem}-{index + 1}.png"))
            bounds = ImageOps.invert(image.convert("L")).getbbox()
            if (
                not bounds
                or min(
                    bounds[0],
                    bounds[1],
                    image.width - bounds[2],
                    image.height - bounds[3],
                )
                < 42
            ):
                raise ValueError(
                    f"Blank page or less than 28 pt margin on page {index + 1}"
                )
    return len(pages)


def verify(folder: Path) -> None:
    exe = office()
    for label, long in [("short", False), ("long", True)]:
        blocks = example(long)
        files = render(blocks)
        doc = folder / f"{label}.docx"
        doc.write_bytes(files["docx"])
        native = folder / f"{label}-native.pdf"
        native.write_bytes(files["pdf"])
        with tempfile.TemporaryDirectory() as profile:
            subprocess.run(
                [
                    str(exe),
                    "-env:UserInstallation=" + Path(profile).resolve().as_uri(),
                    "--headless",
                    "--norestore",
                    "--convert-to",
                    "pdf:writer_pdf_Export",
                    "--outdir",
                    str(folder),
                    str(doc),
                ],
                check=True,
                timeout=90,
                capture_output=True,
            )
        for path in (doc.with_suffix(".pdf"), native):
            count = inspect_pages(path, blocks)
            if (count > 1) != long:
                raise ValueError(f"Unexpected pagination for {path.name}")
            print(f"PASS {path.name}: {count} page(s), text, margins and headings")


if __name__ == "__main__":
    output = ROOT / "private" / "layout-checks"
    output.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(dir=output, prefix="review-"))
    print("Review page images in", run, flush=True)
    verify(run)
