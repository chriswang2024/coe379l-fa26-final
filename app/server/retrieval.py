import json
import numpy as np

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .schemas import Passage, RetrievalResult

# load and validate passages from the json corpus
def load_corpus(path: str) -> list[Passage]:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)

    # convert corpus entries into typed passage objects
    passages = [Passage.model_validate(p) for p in data]

    # reject empty corpus
    if not passages:
        raise ValueError("Corpus is empty")

    # check that every passage has a unique id
    ids = [p.id for p in passages]

    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate passage IDs")

    return passages


# lexical retrieval
class LexicalRetriever:

    def __init__(self, passages: list[Passage]):
        self.passages = passages

        # configure tf-idf vectorization and tokenization
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2),

            # token_pattern v1 : r"(?u)\b[\w#.-]+\b"
            # to preserve programming language names like c++ and c#
            token_pattern=r"(?u)\b\w+(?:\+\+|#)|\b[\w#.-]+\b"
        )

        # combine passage titles, sections, and text for retrieval
        documents = [
            f"{p.title} {p.section} {p.text}"
            for p in passages
        ]

        # build vocabulary and compute corpus tf-idf vectors
        self.sparse_matrix = self.vectorizer.fit_transform(documents)

    # retrieve top k passages ranked by cosine similarity
    def retrieve(
        self,
        query: str,
        k: int = 3
    ) -> list[RetrievalResult]:

        # return no results for a nonpositive retrieval count
        if k <= 0:
            return []

        # transform the query using existing corpus vocabulary
        query_vector = self.vectorizer.transform([query])

        # calculate similarity between the query and each passage
        scores = cosine_similarity(
            query_vector,
            self.sparse_matrix
        ).ravel()

        # sort passage indices by descending similarity score
        order = np.argsort(scores)[::-1]

        # return the top k passages with positive similarity scores
        return [
            RetrievalResult(
                passage=self.passages[index],
                score=float(scores[index])
            )
            for index in order[:k]
            if scores[index] > 0
        ]

class DenseRetriever:
    def __init__(self, passages: list[Passage]):
        from sentence_transformers import SentenceTransformer

        self.passages = passages

        # load the pretrained embedding model
        self.embedding_model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )

        documents = [
            f"{p.title} {p.section} {p.text}"
            for p in passages
        ]

        # encode all passages into normalized vectors
        self.dense_matrix = self.embedding_model.encode(
            documents,
            normalize_embeddings=True
        )

    def retrieve(
        self, query: str, k: int = 3
    ) -> list[RetrievalResult]:

        if k <= 0:
            return []

        # encode the query into a normalized vector
        query_vector = self.embedding_model.encode(
            [query],
            normalize_embeddings=True
        )[0]

        # calculate cosine similarity using normalized vectors
        scores = self.dense_matrix @ query_vector

        # rank passages by similarity
        order = np.argsort(scores)[::-1]

        return [
            RetrievalResult(
                passage=self.passages[index],
                score=float(scores[index])
            )
            for index in order[:k]
        ]