from typing import List, Any

import pandas as pd

import helpers as hlr
import numpy as np
from collections import Counter, defaultdict


def non_stop_tokenize(document, addition_stopwords):
    return [token.lemma_ for token in document
            if (hlr.is_not_stop_word(token) and token.lemma_ not in addition_stopwords)]


def non_stop_non_ents_tokenize(document, addition_stopwords):
    return [token.lemma_ for token in document
            if (hlr.is_not_stop_word(token) and token.lemma_ not in addition_stopwords)
            and token.ent_iob_ == 'O']


def entities_tokenize(document, entities):
    ents = []
    for e in document.ents:
        if e.label_ in entities[0]:
            ents.append(f'{e.text.strip()}_{e.label_}')
        elif e.label_ in entities[1]:
            ents.append(e.label_)
    return ents


def get_most_common_tokens(doc, tokenizer, addition_stopwords=None, num_commons=7, min_word_doc_frequency=2):
    addition_stopwords = hlr.list_or_none(addition_stopwords)

    words = tokenizer(doc, addition_stopwords)

    if type(min_word_doc_frequency) is int:
        min_word_doc_frequency_int = min_word_doc_frequency
    elif type(min_word_doc_frequency) == float:
        min_word_doc_frequency_int = min_word_doc_frequency * len(words)
    else:
        raise ValueError('min_word_doc_frequency must be int or float')

    most_common_words_counted = Counter(words).most_common(num_commons)

    return [common_word
            for common_word, frequency in most_common_words_counted
            if frequency > min_word_doc_frequency_int]


def create_tokenizer(addition_stopwords=None, entities=None, analyzer='word', num_commons=7, min_word_doc_frequency=2):
    # TODO ask chatGPT create the documentation
    """
     returns list of non_stops words in the nlp doc.
     If entities parameter is not `None`, adds to the list entities from the doc.
     The `entities` parameter must be a tuple

    """
    addition_stopwords = hlr.list_or_none(addition_stopwords)

    def tokenizer(doc):
        # TODO ask chatGPT create the documentation

        if analyzer == 'word':
            tokens = get_most_common_tokens(doc, non_stop_tokenize, addition_stopwords, num_commons,
                                            min_word_doc_frequency)
        elif analyzer == 'entity' and entities is not None:
            tokens = entities_tokenize(doc, entities)
        elif analyzer == 'both' and entities is not None:
            tokens = get_most_common_tokens(doc, non_stop_non_ents_tokenize, addition_stopwords, num_commons,
                                            min_word_doc_frequency)
            tokens.extend(entities_tokenize(doc, entities))
        else:
            raise ValueError(
                'analyzer must be either `word` or `entity` or `both`. If analyzer is `entity` or `both` the parametr `entities` must not be `None`')

        return np.array(tokens)

    return tokenizer


def vocabulary_common_words(docs,
                            addition_stopwords=None, entities=None, analyzer='word',
                            num_commons=7, min_word_doc_frequency=2, min_word_corpus_frequency=2,
                            min_ent_corpus_frequency=2):
    """ returns a list of the most common words in an iterable of nlp documents.

    addition_stopwords: list, default None -- list of words which will be considered as stopwords
        in addition to stop tokens defined in the given nlp documents.

    entities: tuple(list of entities for values, list of entities for labels), default None --
       lists of strings containing spacy label of entities to add to the vocabulary.
       The first list must contain labels of entities which will be added to the vocabulary along with their text,
       the second one will be added to the vocabulary as it is.
       If None (default) the transform method will not take into account entities.

    num_commons: int, default 7 -- number of most common words in a document which become candidates
        for adding to the words' vocabulary.

    min_word_doc_frequency: int, float, default 2 -- min frequency of a word in a document to become a candidate
        for adding the word to the words' vocabulary.
        If float, the parameter represents a proportion of a document, integer absolute counts.

    min_word_corpus_frequency: int, float, default 2 -- min frequency of documents containing a word in the given set of documents
        to add the word to the words' vocabulary.
        If float, the parameter represents a proportion of a document, integer absolute counts.


    min_ent_corpus_frequency: int, default 2 -- min frequency of documents containing an entity in the given set of documents
        to add the entity to the entities' vocabulary.
    """

    addition_stopwords = hlr.list_or_none(addition_stopwords)
    if type(min_word_corpus_frequency) is int:
        min_word_corpus_frequency_int = min_word_corpus_frequency
    elif type(min_word_corpus_frequency) is float:
        min_word_corpus_frequency_int = min_word_corpus_frequency * len(docs)
    else:
        raise ValueError('min_word_corpus_frequency must be int or float')

    word_doc_frequency_counter = defaultdict(int)
    entity_doc_frequency_counter = defaultdict(int)
    if analyzer == 'word':
        for doc in docs:
            # collect most common words of a document and count documents, containing them
            tokens = get_most_common_tokens(doc, non_stop_tokenize, addition_stopwords, num_commons,
                                                      min_word_doc_frequency)
            for token in tokens:
                word_doc_frequency_counter[token] += 1

        most_common_tokens = [word for word, frequency in word_doc_frequency_counter.items()
                             if frequency >= min_word_corpus_frequency_int]
    elif analyzer == 'entity' and entities is not None:
        for doc in docs:
            # collect set of the doc's entities - we don't need the number of them.
            tokens = {f'{ent.text.strip()}_{ent.label_}' for ent in doc.ents if ent.label_ in entities[0]}

            # count the number of docs where the entities are encountered
            for token in tokens:
                entity_doc_frequency_counter[token] += 1

        most_common_tokens = [ent for ent, frequency in entity_doc_frequency_counter.items()
                                  if frequency >= min_ent_corpus_frequency]
        most_common_tokens.extend(entities[1])

    elif analyzer == 'both' and entities is not None:
        for doc in docs:
            # collect most common words of a document and count documents, containing them
            tokens = get_most_common_tokens(doc, non_stop_non_ents_tokenize, addition_stopwords, num_commons,
                                            min_word_doc_frequency)
            # collect set of the doc's entities - we don't need the number of them.
            doc_ents = {f'{ent.text.strip()}_{ent.label_}' for ent in doc.ents if ent.label_ in entities[0]}
            tokens.extend(list(doc_ents))
            # count the number of docs where the entities are encountered
            for token in tokens:
                word_doc_frequency_counter[token] += 1

        most_common_tokens = [word for word, frequency in word_doc_frequency_counter.items()
                             if frequency >= min_word_corpus_frequency_int]
        most_common_tokens.extend([ent for ent, frequency in entity_doc_frequency_counter.items()
                                  if frequency >= min_ent_corpus_frequency])
        most_common_tokens.extend(entities[1])
    else:
        raise ValueError(
            'analyzer must be either `word` or `entity` or `both`. If analyzer is `entity` or `both` the parametr `entities` must not be `None`')

    return most_common_tokens, create_tokenizer(addition_stopwords, entities, analyzer)
