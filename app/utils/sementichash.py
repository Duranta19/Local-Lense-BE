import hashlib
import numpy as np

class SemanticHasher:
    @staticmethod
    def semantic_hash(vector, precision=2):
        rounded = np.round(vector, precision)

        vector_string = ",".join(map(str, rounded))

        return hashlib.md5(vector_string.encode()).hexdigest()