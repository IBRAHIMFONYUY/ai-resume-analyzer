"""
Production-Ready Resume File Processor
Supports TXT, PDF, and DOCX extraction with validation and cleanup
"""

import os
import re
import logging
from typing import Dict
from io import BytesIO
import io

logger = logging.getLogger(__name__)

# =========================
# Optional Dependencies
# =========================

try:
    import PyPDF2

    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    from pdfminer.high_level import extract_text as pdfminer_extract_text

    PDFMINER_AVAILABLE = True
except ImportError:
    PDFMINER_AVAILABLE = False

try:
    from docx import Document

    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


class FileProcessor:
    """
    Handles extraction and validation of resume files.
    """

    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

    SUPPORTED_FORMATS = {
        ".txt": ["text/plain"],
        ".pdf": ["application/pdf"],
        ".docx": [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ],
    }

    def extract_text(self, file) -> str:
        """
        Extract text from uploaded file.
        """

        if not file:
            raise ValueError("No file provided")

        if not self.validate_file(file):
            raise ValueError("Invalid or unsupported file")

        extension = os.path.splitext(file.name)[1].lower()

        extractors = {
            ".txt": self._extract_from_text,
            ".pdf": self._extract_from_pdf,
            ".docx": self._extract_from_docx,
        }

        extractor = extractors.get(extension)

        if not extractor:
            raise ValueError(f"Unsupported file type: {extension}")

        text = extractor(file)

        if not text or not text.strip():
            raise ValueError("No readable text found in file")

        return TextCleaner.clean_text(text)

    # =========================
    # TXT
    # =========================

    def _extract_from_text(self, file) -> str:
        """
        Extract text from plain text file with encoding fallback.
        """

        file.seek(0)
        raw = file.read()

        if isinstance(raw, str):
            return raw

        encodings = ["utf-8", "latin-1", "cp1252"]

        for encoding in encodings:
            try:
                return raw.decode(encoding)
            except UnicodeDecodeError:
                continue

        raise ValueError("Unable to decode text file")

    # =========================
    # PDF
    # =========================

    def _extract_from_pdf(self, file) -> str:
        import io

        errors = []

        try:
            file.seek(0)
            stream = io.BytesIO(file.read())
        except Exception as e:
            raise ValueError(f"Cannot read file: {e}")

        # -------- pdfminer (BEST FIXED USAGE) --------
        if PDFMINER_AVAILABLE:
            try:
                stream.seek(0)
                text = pdfminer_extract_text(stream)

                if text and text.strip():
                    return text

            except Exception as e:
                errors.append(f"pdfminer: {e}")
                logger.warning(f"pdfminer failed: {e}")

        # -------- PyPDF2 fallback --------
        if PYPDF2_AVAILABLE:
            try:
                stream.seek(0)
                reader = PyPDF2.PdfReader(stream)

                text = "\n".join(page.extract_text() or "" for page in reader.pages)

                if text.strip():
                    return text

            except Exception as e:
                errors.append(f"PyPDF2: {e}")
                logger.warning(f"PyPDF2 failed: {e}")

        raise ValueError("PDF extraction failed: " + " | ".join(errors))

    # =========================
    # DOCX
    # =========================

    def _extract_from_docx(self, file) -> str:
        """
        Extract text from DOCX files.
        """

        if not DOCX_AVAILABLE:
            raise ValueError("python-docx is not installed")

        try:
            file.seek(0)

            doc = Document(file)

            lines = []

            # Paragraphs
            for paragraph in doc.paragraphs:
                text = paragraph.text.strip()

                if text:
                    lines.append(text)

            # Tables
            for table in doc.tables:
                for row in table.rows:

                    cells = []

                    for cell in row.cells:
                        value = cell.text.strip()

                        if value and value not in cells:
                            cells.append(value)

                    if cells:
                        lines.append(" | ".join(cells))

            return "\n".join(lines)

        except Exception as e:
            logger.exception("DOCX extraction failed")
            raise ValueError(f"DOCX extraction error: {e}")

    # =========================
    # Validation
    # =========================

    def validate_file(self, file) -> bool:
        """
        Validate uploaded file.
        """

        try:
            if not file:
                return False

            extension = os.path.splitext(file.name)[1].lower()

            if extension not in self.SUPPORTED_FORMATS:
                return False

            if file.size > self.MAX_FILE_SIZE:
                return False

            content_type = getattr(file, "content_type", None)

            if content_type:
                allowed_types = self.SUPPORTED_FORMATS[extension]

                if content_type not in allowed_types:
                    return False

            return True

        except Exception:
            return False

    # =========================
    # File Info
    # =========================

    def get_file_info(self, file) -> Dict:
        """
        Return metadata about uploaded file.
        """

        return {
            "name": getattr(file, "name", ""),
            "size": getattr(file, "size", 0),
            "extension": os.path.splitext(file.name)[1].lower(),
            "content_type": getattr(file, "content_type", ""),
            "valid": self.validate_file(file),
        }


class TextCleaner:
    """
    Cleans and extracts structured information from resumes.
    """

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean extracted resume text while preserving structure.
        """

        if not text:
            return ""

        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")

        # Remove excessive spaces
        text = re.sub(r"[ \t]+", " ", text)

        # Remove excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)

        # Remove null bytes
        text = text.replace("\x00", "")

        return text.strip()

    @staticmethod
    def extract_contact_info(text: str) -> Dict:
        """
        Extract contact details from resume text.
        """

        if not text:
            return {}

        contact_info = {
            "email": None,
            "phone": None,
            "linkedin": None,
            "github": None,
        }

        # =========================
        # Email
        # =========================

        email_pattern = r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"

        email_match = re.search(email_pattern, text)

        if email_match:
            contact_info["email"] = email_match.group(0)

        # =========================
        # International Phone
        # =========================

        phone_pattern = (
            r"(\+?\d{1,4}[\s\-\.]?)?"
            r"(\(?\d{2,4}\)?[\s\-\.]?)?"
            r"\d{3,4}[\s\-\.]?\d{3,4}"
        )

        phone_match = re.search(phone_pattern, text)

        if phone_match:
            contact_info["phone"] = phone_match.group(0)

        # =========================
        # LinkedIn
        # =========================

        linkedin_pattern = (
            r"(https?:\/\/)?(www\.)?" r"linkedin\.com\/in\/[A-Za-z0-9_-]+"
        )

        linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)

        if linkedin_match:
            value = linkedin_match.group(0)

            if not value.startswith("http"):
                value = "https://" + value

            contact_info["linkedin"] = value

        # =========================
        # GitHub
        # =========================

        github_pattern = r"(https?:\/\/)?(www\.)?" r"github\.com\/[A-Za-z0-9_-]+"

        github_match = re.search(github_pattern, text, re.IGNORECASE)

        if github_match:
            value = github_match.group(0)

            if not value.startswith("http"):
                value = "https://" + value

            contact_info["github"] = value

        return contact_info
