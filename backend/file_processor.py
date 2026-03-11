import os
import json
import re
import logging
import pandas as pd
import pdfplumber
import docx
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

from PIL import Image


class FileProcessor:
    """
    FileProcessor class responsible for ingesting multiple file formats
    and converting them into standardized text for PII scanning.

    It also stores metadata about the original file.
    """

    def __init__(self):
        """Initialize logger and supported formats."""

        logging.basicConfig(
            filename="logs.txt",
            level=logging.ERROR,
            format="%(asctime)s - %(levelname)s - %(message)s"
        )

        self.supported_formats = {
            ".pdf": self.extract_pdf,
            ".docx": self.extract_docx,
            ".sql": self.extract_sql,
            ".csv": self.extract_csv,
            ".json": self.extract_json,
            ".txt": self.extract_text,
            ".png": self.extract_image,
            ".jpg": self.extract_image,
            ".jpeg": self.extract_image
        }

    def get_metadata(self, file_path):
        """
        Extract metadata such as filename, extension, and file size.
        """

        return {
            "filename": os.path.basename(file_path),
            "extension": os.path.splitext(file_path)[1],
            "size_bytes": os.path.getsize(file_path)
        }

    def extract_pdf(self, file_path):
        """
        Extract text from PDF using pdfplumber.
        """

        text = ""

        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    content = page.extract_text()
                    if content:
                        text += content + "\n"

        except Exception as e:
            logging.error(f"PDF extraction failed for {file_path}: {e}")

        return text

    def extract_docx(self, file_path):
        """
        Extract text from DOCX files.
        """

        text = ""

        try:
            document = docx.Document(file_path)

            for para in document.paragraphs:
                text += para.text + "\n"

        except Exception as e:
            logging.error(f"DOCX extraction failed for {file_path}: {e}")

        return text

    def extract_sql(self, file_path):
        """
        Extract values from SQL INSERT statements only.
        Ignore schema definitions like CREATE TABLE.
        """

        extracted_data = ""

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()

            insert_pattern = re.findall(
                r"INSERT INTO.*?VALUES\s*\((.*?)\);",
                content,
                re.IGNORECASE | re.DOTALL
            )

            for values in insert_pattern:
                extracted_data += values + "\n"

        except Exception as e:
            logging.error(f"SQL extraction failed for {file_path}: {e}")

        return extracted_data

    def extract_csv(self, file_path):
        """
        Extract text from CSV files using pandas.
        """

        try:
            df = pd.read_csv(file_path)
            return df.to_string()

        except Exception as e:
            logging.error(f"CSV extraction failed for {file_path}: {e}")
            return ""

    def extract_json(self, file_path):
        """
        Extract JSON content and convert it to formatted text.
        """

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                data = json.load(file)

            return json.dumps(data, indent=4)

        except Exception as e:
            logging.error(f"JSON extraction failed for {file_path}: {e}")
            return ""

    def extract_text(self, file_path):
        """
        Extract raw text from TXT files.
        """

        try:
            with open(file_path, "r", encoding="utf-8") as file:
                return file.read()

        except Exception as e:
            logging.error(f"Text extraction failed for {file_path}: {e}")
            return ""

    def extract_image(self, file_path):
        """
        Extract text from images using OCR (pytesseract).
        """

        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return text

        except Exception as e:
            logging.error(f"OCR extraction failed for {file_path}: {e}")
            return ""

    def process_file(self, file_path):
        """
        Master function that detects file type
        and calls the appropriate extraction function.
        """

        extension = os.path.splitext(file_path)[1].lower()

        if extension not in self.supported_formats:
            return {
                "metadata": self.get_metadata(file_path),
                "text": "",
                "error": "Unsupported file format"
            }

        extractor = self.supported_formats[extension]

        try:
            text = extractor(file_path)

            return {
                "metadata": self.get_metadata(file_path),
                "text": text
            }

        except Exception as e:
            logging.error(f"Processing failed for {file_path}: {e}")

            return {
                "metadata": self.get_metadata(file_path),
                "text": ""
            }   