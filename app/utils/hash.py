import hashlib

class Hasher:
    @staticmethod
    def exact_hash(text: str) -> str:
        return hashlib.sha256(text.encode()).hexdigest()