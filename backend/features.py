from sentence_transformers import SentenceTransformer

# One shared encoder, so training and the live app see questions the same way
encoder = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def embed(questions):
    return encoder.encode(list(questions))
