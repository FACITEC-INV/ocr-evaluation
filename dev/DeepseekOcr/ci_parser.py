# ci_parser_fuzzy_clean.py

import re
import json
from fuzzywuzzy import fuzz

class CIParser:
    def __init__(self, threshold=70):
        """
        threshold: minimum similarity percentage for a label match
        """
        self.threshold = threshold
        # Document label variants to recognize
        self.label_map = {
            "surnames": ["apellidos", "apellido", "apellido y nombre", "apellidos y nombres", "apellido/s y nombre/s"],
            "date_of_birth": ["fecha de nacimiento", "nacimiento", "f.nac"],
            "place_of_birth": ["lugar de nacimiento", "nacido en", "lugar de naci"],
            "expiration_date": ["fecha de vencimiento", "vence", "vencimiento"],
            "sex": ["sexo", "genero", "género", "sex"],
            "document_number": ["documento", "num. documento", "número de documento", "dni", "cedula"]
        }

    # -----------------------------
    # OCR cleanup
    # -----------------------------
    def _clean_ocr_text(self, ocr_text: str) -> str:
        """
        Remove <|ref|> and <|det|> references from OCR text,
        retaining only the text content.
        """
        # Capture text blocks following grounding tags
        lines = re.findall(
            r'<\|ref\|>text<\|/ref\|><\|det\|>\[\[.*?\]\]<\|/det\|>\s*(.*?)\s*(?=(<\|ref\|>|$))',
            ocr_text,
            re.DOTALL
        )
        # Extract cleaned text
        cleaned_lines = [line[0].strip() for line in lines if line[0].strip()]
        # Join cleaned text with line breaks
        return "\n".join(cleaned_lines)

    # -----------------------------
    # Label matching
    # -----------------------------
    def _match_label(self, text):
        """
        Return the field key with the highest fuzzywuzzy similarity
        """
        best_score = 0
        best_key = None
        for key, labels in self.label_map.items():
            for label in labels:
                score = fuzz.ratio(text.lower(), label.lower())
                if score > best_score:
                    best_score = score
                    best_key = key
        if best_score >= self.threshold:
            return best_key
        return None

    # -----------------------------
    # Main parsing
    # -----------------------------
    def parse(self, ocr_text: str) -> dict:
        """
        Clean OCR text and return structured fields
        """
        self.fields = {
            "surnames": "",
            "given_names": "",
            "date_of_birth": "",
            "place_of_birth": "",
            "expiration_date": "",
            "sex": "",
            "document_number": ""
        }

        cleaned_text = self._clean_ocr_text(ocr_text)
        lines = [l.strip() for l in cleaned_text.split("\n") if l.strip()]

        skip_next = False
        for i, line in enumerate(lines):
            if skip_next:
                skip_next = False
                continue

            label_key = self._match_label(line)
            if label_key == "surnames":
                # Read surnames from the next line
                if i + 1 < len(lines):
                    self.fields["surnames"] = lines[i+1]
                # Read given names from the line after surnames
                if i + 2 < len(lines):
                    next_label = self._match_label(lines[i+2])
                    if next_label is None:  # Unless it is another label
                        self.fields["given_names"] = lines[i+2]
                        skip_next = True  # Skip this line on the next iteration
            elif label_key in ["date_of_birth", "place_of_birth", "expiration_date", "sex"]:
                if i + 1 < len(lines):
                    self.fields[label_key] = lines[i+1]
            elif label_key == "document_number":
                self.fields["document_number"] = line

        # Find a document number if no label matched
        if not self.fields["document_number"]:
            match = re.search(r"\b\d{6,8}\b", cleaned_text)
            if match:
                self.fields["document_number"] = match.group()

        return self.fields

    # -----------------------------
    # JSON output
    # -----------------------------
    def to_json(self) -> str:
        return json.dumps(self.fields, indent=2, ensure_ascii=False)
