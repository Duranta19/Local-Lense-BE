import re
import spacy
from sentence_transformers import SentenceTransformer

class TextSanitizeService:
    def __init__(self):
        self.patterns = [
            (r"\s+", " "),
            (r"http\S+", ""),
            (r"[^\w\s\?\-]", ""),
        ]
        self.nlp = spacy.load("en_core_web_sm")
        self.model = SentenceTransformer("all-MiniLM-L6-v2")

    def regex_cleaner(self, text: str) -> str:
        text = text.strip().lower()

        for pattern, replacement in self.patterns:
            text = re.sub(pattern, replacement, text)

        return text.strip()

    def clean_spacy(self, text: str) -> str:
        doc = self.nlp(text)
        tokens = []
        STOP_POS = {"DET", "PRON", "AUX", "PART"}
        for token in doc:
            if (
                not token.is_stop
                and not token.is_punct
                and token.pos_ not in STOP_POS
            ):
                tokens.append(token.lemma_)

        return " ".join(tokens)

    def embed(self, text: str):
        return self.model.encode(text).tolist()


    def query_clean(self, query: str) -> dict:
        try:
            regex_cleaned = self.regex_cleaner(query)
            embedded = self.embed(regex_cleaned)
            semantic_cleaned = self.clean_spacy(regex_cleaned)

            return {
                "original": query,
                "regex_cleaned": regex_cleaned,
                "semantic_cleaned": semantic_cleaned,
                "embedding": embedded,
            }
        except Exception as e:
            print(f"Query Sanitization Error: {str(e)}")
            raise Exception(f"Query Sanitization Error: {str(e)}")
       
