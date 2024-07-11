from typing import List, Any

import pandas as pd
import numpy as np
from collections import  defaultdict
from sklearn.base import BaseEstimator
import helpers as hlr


class StopWordsRemover:
    """
    transforms nlp Doc into a string with stop words removed.
    Data for transform is a set of nlp documents
    """

    def __init__(self, nlp, addition_stopwords=None, ):
        try:
            self.addition_stopwords = hlr.list_or_none(addition_stopwords)
        except ValueError:
            raise ValueError('addition_stopwords must be None or iterable')
        self.nlp = nlp
        self.vector_length = len(nlp('word').vector)

    def transform(self, docs):
        if len(docs) == 0:
            return [np.zeros(self.vector_length)]
        res = []
        for doc in docs:
            vec_sum = np.zeros(self.vector_length)
            counter = 0
            for token in doc:
                if self.__is_not_stop_token(token):
                    vec_sum += self.__get_lemma_vector(token)
                    counter += 1

            if counter == 0:
                res.append(vec_sum)
            else:
                res.append(vec_sum / counter)

        return res

    def __is_not_stop_token(self, token):
        return hlr.is_not_stop_word(token) and token.lemma_ not in self.addition_stopwords and token.ent_iob_ == 'O'

    def __get_lemma_vector(self, token):
        if token.text == token.lemma_:
            return token.vector
        else:
            return self.nlp(token.lemma_).vector


class DocumentVector(BaseEstimator):
    """
    transforms nlp Doc into its vector representation.
    Data for fit, transform is a set of nlp documents
    """
    def __init__(self, addition_stopwords=None,no_entities=False):
        self.__features_len = 300
        try:
            self.addition_stopwords = hlr.list_or_none(addition_stopwords)
        except ValueError:
            raise ValueError('addion_stopwords must be None or iterable')
        self.no_entities = no_entities

    def fit(self, docs, y=[], **kwargs):
        self.__features_len = len(docs[0].vector)
        return self

    def transform(self, docs, y=[], **kwargs):
        res = np.empty((len(docs), self.__features_len))
        for i, doc in enumerate(docs):
            res[i] = np.mean([token.vector for token in doc if self.__is_not_stop_token(token)], axis=0)
        return res

    def fit_transform(self, docs, y=[], **kwargs):
        return self.fit(docs, y, **kwargs).transform(docs, y, **kwargs)

    def get_feature_names_out(self):
        return [i for i in range(self.__features_len)]

    def __is_not_stop_token(self, token):
        if self.no_entities:
            return (hlr.is_not_stop_word(token) and
                    token.lemma_ not in self.addition_stopwords and token.ent_iob_ == 'O')
        else:
            return (hlr.is_not_stop_word(token) and
                    token.lemma_ not in self.addition_stopwords)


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
        to add the entity to the entities' vocabulary. It is not used now, it was used when the class counted all entities, not got vectors
    """

    def __init__(self, nlp_model, addition_stopwords=None, entities=None, analyzer='word', num_commons=7,
                 min_word_doc_frequency=2, min_ent_corpus_frequency=2):
        try:
            self.addition_stopwords = hlr.list_or_none(addition_stopwords)
        except ValueError:
            raise ValueError('addion_stopwords must be None or iterable')

        self.nlp_model = nlp_model
        self.entities = entities
        self.analyzer = analyzer
        self.num_commons = num_commons
        self.min_word_doc_frequency = min_word_doc_frequency
        self.min_ent_corpus_frequency = min_ent_corpus_frequency

    def fit(self, docs, y=[], **kwargs):
        if self.analyzer == 'word' and self.entities is None:
            self.tokenizer = lambda document: \
                [{'token': token, 'lemma': token.lemma_} for token in document
                    if self.__is_not_stop_token(token)
                ]

        elif self.analyzer == 'both'  and self.entities is not None:
            self.tokenizer = lambda document: \
                [{'token': token, 'lemma': token.lemma_} for token in document
                    if self.__is_not_stop_token(token)
                    and token.ent_iob_ == 'O'
                ]
        elif self.analyzer == 'entity'  and self.entities is not None:
            self.tokenizer = lambda document: \
                [{'token': token, 'lemma': token.lemma_} for e in document.ents if e.label_ in self.entities[0] for token in e]
        else:
            raise ValueError(
                'analyzer must be either `word` or `entity` or `both`. If analyzer is `entity` or `both` the parametr `entities` must not be `None`')

        return self

    def get_common_entities_vocabulary(self, docs):
        """
        it is not used now, it was used when the class counted all entities, not got vectors
        """
        if not self.entities:
            return None

        ents_counter = defaultdict(int)
        for doc in docs:
            # collect set of the doc's entities - we don't need the number of them.
            doc_ents = {(ent.text.strip(), ent.label_) for ent in doc.ents if ent.label_ in self.entities[0]}

            # count the number of docs where the entities are encountered
            for ent in doc_ents:
                ents_counter[ent] += 1

        ser = pd.Series(ents_counter)
        entities_vocabulary = ser[ser >= self.min_ent_corpus_frequency].index.to_list()
        entities_vocabulary.extend(self.entities[1])

        return entities_vocabulary

    def get_feature_names_out(self):
        vocab = [i for i in range(self.nlp_model.vocab.vectors_length)]
        if self.entities is not None:
            vocab.extend(self.entities[1])
        return vocab

    def __is_not_stop_token(self, token):
        return (hlr.is_not_stop_word(token) and
                token.lemma_ not in self.addition_stopwords)

    def __get_vector_of_common_words(self, doc):
        tokens = pd.DataFrame(self.tokenizer(doc))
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
                if token.text == lemma:
                    vector = token.vector
                    break
            if vector is None:
                vector = self.nlp_model(lemma).vector

            doc_vector += vector * group_data['count'].iloc[0]
            sum_counter += group_data['count'].iloc[0]

        return doc_vector, sum_counter

    def __get_vector_of_entities(self, doc):
        ents_counter = defaultdict(int)
        doc_vector = np.zeros(300)
        sum_counter = 0
        for e in doc.ents:
            # collect tokens which entities consist of
            if e.label_ in self.entities[0]:
                for token in e:
                    if token.text == token.lemma_:
                        vector = token.vector
                    else:
                        vector = self.nlp_model(token.lemma_).vector
                    doc_vector += vector
                    sum_counter += 1

            # count entities only by their labels
            elif e.label_ in self.entities[1]:
                ents_counter[e.label_] += 1

        return doc_vector, sum_counter, ents_counter

    def transform(self, docs, y=[], **kwargs):

        res = []
        entities_counted: list[defaultdict[Any, int]] = []

        if self.analyzer == 'word':
            for doc in docs:
                doc_weighted_vector, tokens_counter = self.__get_vector_of_common_words(doc)
                res.append(doc_weighted_vector / tokens_counter)

        elif self.analyzer == 'entity':
            for doc in docs:
                doc_ents_weighted_vector, tokens_ents_counter, ents_label_counter = self.__get_vector_of_entities(doc)
                if tokens_ents_counter == 0:
                    res.append(doc_ents_weighted_vector)
                else:
                    res.append(doc_ents_weighted_vector / tokens_ents_counter)
                entities_counted.append(ents_label_counter)

        elif self.analyzer == 'both':
            for doc in docs:
                doc_weighted_vector, tokens_counter = self.__get_vector_of_common_words(doc)
                doc_ents_weighted_vector, tokens_ents_counter, ents_label_counter = self.__get_vector_of_entities(doc)
                res.append((doc_weighted_vector + doc_ents_weighted_vector) / (tokens_counter + tokens_ents_counter))
                entities_counted.append(ents_label_counter)

        if self.entities:
            res = np.concatenate(
                (res, pd.DataFrame(entities_counted, columns=self.entities[1]).fillna(0).astype('int16')),
                axis=1)
        else:
            res = np.array(res)
        return res

    def fit_transform(self, docs, y=[], **kwargs):
        return self.fit(docs, y, **kwargs).transform(docs, y, **kwargs)

