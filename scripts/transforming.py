from typing import List, Any

import pandas as pd

import helpers as hlr
import numpy as np
from collections import Counter, defaultdict
from sklearn.base import BaseEstimator


class DocumentVector(BaseEstimator):
    """
    transforms nlp Doc into its vector representation.
    Data for fit, transform is a set of nlp documents
    """

    def fit(self, docs, y=[], **kwargs):
        return self

    def transform(self, docs, y=[], **kwargs):
        return np.array([doc.vector for doc in docs])

    def fit_transform(self, docs, y=[], **kwargs):
        return self.fit(docs, y, **kwargs).transform(docs, y, **kwargs)


class CommonTokensVectorizer(BaseEstimator):
    """
    transforms nlp Doc into a vector of its most common tokens.
    Data for fit, transform is a set of nlp documents

    nlp_model -- a trained spacy nlp model

    addition_stopwords: list, default None -- list of words which will be considered as stopwords during transformation
    in addition to stop tokens  defined in given nlp documents.

    entities: tuple(list of entities for values, list of entities for labels), default None --
       lists of strings containing spacy label of entities to add to features.
       The first list must contain labels of entities which will be added to vocabulary along with their text,
       the second one will be added to vocabulary as it is.
       If None (default) the transform method will not take into account entities.

    num_commons: int, default 7 -- number of most common tokens to consider during transformation.

    min_word_doc_frequency: int, default 2 -- min frequency of words in a document to consider it as a common token.

    min_ent_corpus_frequency: int, default 2 -- min frequency of documents containing an entity in the given set of documents
        to add the entity to the entities' vocabulary.
    """

    def __init__(self, nlp_model, addition_stopwords=None, entities=None, num_commons=7,
                 min_word_doc_frequency=2, min_ent_corpus_frequency=2):
        try:
            self.addition_stopwords = hlr.list_or_none(addition_stopwords)
        except ValueError:
            raise ValueError('addion_stopwords must be None or iterable')

        self.nlp_model = nlp_model
        self.entities = entities
        self.num_commons = num_commons
        self.min_word_doc_frequency = min_word_doc_frequency
        self.min_ent_corpus_frequency = min_ent_corpus_frequency

        self.entities_value_vocabulary = None
        self.entities_label_vocabulary = None

    def fit(self, docs, y=[], **kwargs):
        # creates vocabulary of entities

        if not self.entities:
            return self

        ents_counter = defaultdict(int)
        for doc in docs:
            # collect set of the doc's entities - we don't need the number of them.
            doc_ents = {(ent.text.strip(), ent.label_) for ent in doc.ents if ent.label_ in self.entities[0]}

            # count the number of docs where the entities are encountered
            for ent in doc_ents:
                ents_counter[ent] += 1

        ser = pd.Series(ents_counter)
        self.entities_value_vocabulary = ser[ser >= self.min_ent_corpus_frequency].index.to_list()
        self.entities_label_vocabulary = self.entities[1]
        return self

    def get_entities_vocabulary(self):
        if self.entities:
            return self.entities_value_vocabulary + self.entities_label_vocabulary
        else:
            return None

    def __is_not_stop_token(self, token):
        return (hlr.is_not_stop_word(token) and
                token.lemma_ not in self.addition_stopwords)

    def transform(self, docs, y=[], **kwargs):

        def non_stop_tokenize(document):
            return [{'token': token, 'lemma': token.lemma_} for token in document
                    if self.__is_not_stop_token(token)
                    ]

        def non_stop_non_envs_tokenize(document):
            return [{'token': token, 'lemma': token.lemma_} for token in document
                    if self.__is_not_stop_token(token)
                    and token.ent_iob_ == 'O'
                    ]

        if self.entities is None:
            tokenize = non_stop_tokenize
        else:
            tokenize = non_stop_non_envs_tokenize
            entities_counted: list[defaultdict[Any, int]] = []

        res = []

        for doc in docs:
            tokens = pd.DataFrame(tokenize(doc))
            # get mean of vectors of most commot lemmas in the doc
            tokens['count'] = tokens.groupby('lemma', sort=False).transform(lambda group: group.count())
            tokens.sort_values(by=['count'], ascending=False, inplace=True)

            doc_vector = np.zeros(300)
            sum_counter = 0
            for i, group in enumerate(tokens.groupby('lemma', sort=False)[['token', 'count']]):
                # deal with first most common tokens
                if i >= self.num_commons:
                    break
                # group is a tuple like
                # ((the values of columns it was grouped by,), dataFrame or 1-demention array corresponding the values)
                # ((lemma,), [token1, token2, ...])
                lemma = group[0]
                group_data = group[1]
                if group_data['count'].iloc[0] < self.min_word_doc_frequency:
                    break
                vector = None
                for token in group_data['token']:
                    if token == lemma:
                        vector = token.vector
                        break
                if not vector:  # vector is still None
                    vector = self.nlp_model(lemma).vector

                doc_vector += vector * group_data['count'].iloc[0]
                sum_counter += group_data['count'].iloc[0]

            res.append(doc_vector / sum_counter)

            # count entities in the doc (if they are in the entities' vocabulary created during `fit` )
            if self.entities:
                ents_counter = defaultdict(int)
                for e in doc.ents:
                    # count entities only by their labels
                    if e.label_ in self.entities_label_vocabulary:
                        ents_counter[e.label_] += 1
                    # count entities along with their values
                    else:
                        ent_text = e.text.strip()
                        if (ent_text, e.label_) in self.entities_value_vocabulary:
                            ents_counter[(ent_text, e.label_)] += 1

                entities_counted.append(ents_counter)

        if self.entities:
            res = np.concatenate(
                (res, pd.DataFrame(entities_counted, columns=self.get_entities_vocabulary()).fillna(0).astype('int16')),
                axis=1)
        else:
            res = np.array(res)
        return res

    def fit_transform(self, docs, y=[], **kwargs):
        return self.fit(docs, y, **kwargs).transform(docs, y, **kwargs)


def non_stop_tokenize(document, addition_stopwords):
    return [token.lemma_ for token in document
            if (hlr.is_not_stop_word(token) and token.lemma_ not in addition_stopwords)]


def non_stop_non_envs_tokenize(document, addition_stopwords):
    return [token.lemma_ for token in document
            if (hlr.is_not_stop_word(token) and token.lemma_ not in addition_stopwords)
            and token.ent_iob_ == 'O']


def create_tokenizer(addition_stopwords, entities=None):
    # TODO ask chatGPT create the documentation
    """
     returns list of non_stops words in the nlp doc.
     If entities parameter is not `None`, adds to the list entities from the doc.
     The `entities` parameter must be a tuple

    """

    def tokenizer(doc):
        # TODO ask chatGPT create the documentation
        if entities is None:
            words = non_stop_tokenize(doc, addition_stopwords)
        else:
            words = non_stop_non_envs_tokenize(doc, addition_stopwords)
            ents = []
            for e in doc.ents:
                if e.label_ in entities[0]:
                    ents.append(f'{e.text.strip()}_{e.label_}')
                elif e.label_ in entities[1]:
                    ents.append(e.label_)
            words.extend(ents)

        return np.array(words)

    return tokenizer


def vocabulary_common_words(docs,
                            addition_stopwords=None, entities=None,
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

    if not addition_stopwords:
        addition_stopwords = []

    if entities is None:
        tokenize = non_stop_tokenize
    else:
        tokenize = non_stop_non_envs_tokenize
        ents_counter = defaultdict(int)

    word_counter = defaultdict(int)
    if type(min_word_corpus_frequency) is int:
        min_word_corpus_frequency_int = min_word_corpus_frequency
    elif type(min_word_corpus_frequency) is float:
        min_word_corpus_frequency_int = min_word_corpus_frequency * len(docs)

    if type(min_word_doc_frequency) is int:
        min_word_doc_frequency_int = min_word_doc_frequency
    for doc in docs:
        # collect and count words
        words = tokenize(doc, addition_stopwords)
        most_common_words_counted = Counter(words).most_common(num_commons)
        if type(min_word_doc_frequency) == float:
            min_word_doc_frequency_int = min_word_doc_frequency * len(words)
        doc_common_words = [common_word
                            for common_word, frequency in most_common_words_counted
                            if frequency > min_word_doc_frequency_int]

        for word in doc_common_words:
            word_counter[word] += 1

        if entities:
            # collect set of the doc's entities - we don't need the number of them.
            doc_ents = {f'{ent.text.strip()}_{ent.label_}' for ent in doc.ents if ent.label_ in entities[0]}

            # count the number of docs where the entities are encountered
            for ent in doc_ents:
                ents_counter[ent] += 1

    most_common_words = [word for word, frequency in word_counter.items()
                         if frequency >= min_word_corpus_frequency_int]

    if entities:
        most_common_words.extend([ent for ent, frequency in ents_counter.items()
                                  if frequency >= min_ent_corpus_frequency])
        most_common_words.extend(entities[1])

    return (most_common_words, create_tokenizer(addition_stopwords, entities))
