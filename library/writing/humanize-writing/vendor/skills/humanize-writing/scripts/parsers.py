from dataclasses import dataclass


@dataclass(frozen=True)
class Word:
    # IDs unique within a sentence; 0 is the virtual root. Paragraph offsets.
    id: int
    head: int
    start: int
    end: int
    text: str
    lemma: str
    pos: str
    dep: str
    morph: dict
    number: bool = False


class Russian:
    lang, engine, model = 'ru', 'stanza', 'syntagrus_nocharlm'

    def __init__(self):
        import stanza
        self.version = stanza.__version__
        self.pipeline = stanza.Pipeline(
            'ru', package='default_fast', processors='tokenize,pos,lemma,depparse',
            download_method=None, use_gpu=False, verbose=False)

    def __call__(self, block):
        for sentence in self.pipeline(block).sentences:
            yield [Word(w.id, w.head, w.start_char, w.end_char, w.text, w.lemma,
                        w.upos, w.deprel, dict(f.split('=', 1) for f in
                                              (w.feats or '').split('|') if f))
                   for w in sentence.words]


class English:
    lang, engine, model = 'en', 'spacy', 'en_core_web_sm'

    def __init__(self):
        import spacy
        self.pipeline = spacy.load(self.model, exclude=['ner'])
        self.version = self.pipeline.meta['version']

    def __call__(self, block):
        for sent in self.pipeline(block).sents:
            yield [Word(t.i + 1, 0 if t.head.i == t.i else t.head.i + 1,
                        t.idx, t.idx + len(t), t.text, t.lemma_, t.pos_,
                        t.dep_.lower(), t.morph.to_dict(), t.like_num) for t in sent]


MODELS = {'ru': Russian, 'en': English}
