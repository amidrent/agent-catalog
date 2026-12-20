from functools import lru_cache

import numpy as np
from huggingface_hub import snapshot_download

MODEL = 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
REVISION = 'e8f8c211226b894fcb81acc59f3b34ba3efd5f42'


def snapshot(*, offline):
    return snapshot_download(MODEL, revision=REVISION, token=False,
                             allow_patterns=['*.json', 'model.safetensors', 'sentencepiece.bpe.model'],
                             local_files_only=offline)


@lru_cache(maxsize=1)
def encoder():
    from sentence_transformers import SentenceTransformer
    try:
        path = snapshot(offline=True)
    except OSError as exc:
        raise OSError('MiniLM is not cached; run scripts/embeddings.py first') from exc
    return SentenceTransformer(path, device='cpu', local_files_only=True,
                               model_kwargs={'use_safetensors': True})


def vectors(rows):
    model = encoder()
    texts = [row.get('clean', row['quote']) for row in rows]
    lengths = model.tokenizer(texts, truncation=False, return_length=True, verbose=False)['length']
    truncated = [row['id'] for row, size in zip(rows, lengths) if size > model.max_seq_length]
    matrix = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    if not np.isfinite(matrix).all():
        raise ValueError('Non-finite MiniLM embedding')
    return matrix, truncated


if __name__ == '__main__':
    # Model acquisition is explicit; scan.py never downloads weights.
    snapshot(offline=False)
    encoder()
