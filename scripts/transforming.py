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


class CommonTokensVector(BaseEstimator):
    """
    transforms nlp Doc into a vector of its most common tokens.
    Data for fit, transform is a set of nlp documents

    nlp_model -- a trained nlp model

    addion_stopwords: list, default None -- list of words which will be considered as stopwords during transformation
    in addition to stop tokens  defined in given nlp documents.

    stoplemma: list, default None -- a token will be considered as a stopword during transformation if its lemma is in the list.

    entities: tuple(list of entities for values, list of entities for labels), default None --
       lists of strings defining spacy label of entities to add to features.
       The first list must contain labels of entities which will be added to vocabulary along with their text,
       the second one will be added to vocabulary as it is.
       If None (default) the transform method will not take into account entities.

    num_commons: int, default 7 -- number of most common tokens to consider during transformation.

    word_doc_frequency: int, default 2 -- min frequency of words in a document to consider as a common token.

    ent_doc_frequency: int, default 2 -- min frequency of entities in a document to add it to entities vocabulary.
    """

    def __init__(self, nlp_model, addion_stopwords=None, stoplemma=None, entities=None, num_commons=7,
                 word_doc_frequency=2, ent_doc_frequency=2):
        try:
            self.addion_stopwords = hlr.list_or_none(addion_stopwords)
        except ValueError:
            raise ValueError('addion_stopwords must be None or iterable')
        try:
            self.stoplemma = hlr.list_or_none(stoplemma)
        except ValueError:
            raise ValueError('stoplemma must be None or iterable')

        self.nlp_model = nlp_model
        self.entities = entities
        self.num_commons = num_commons
        self.word_doc_frequency = word_doc_frequency
        self.ent_doc_frequency = ent_doc_frequency

        self.entities_vocabulary = None

    def fit(self, docs, y=[], **kwargs):
        # creates vocabulary of entities

        if not self.entities:
            return self

        ents_counter = defaultdict(int)
        for doc in docs:
            # collect set of the doc's entities - we don't need the number of them.
            doc_ents = {(ent.text, ent.label_) for ent in doc.ents if ent.label_ in self.entities[0]}

            # count the number of docs where the entities are encountered
            for ent in doc_ents:
                ents_counter[ent] += 1

        ser = pd.Series(ents_counter)
        self.entities_value_vocabulary = ser[ser >= self.ent_doc_frequency].index.to_list()
        self.entities_label_vocabulary = self.entities[1]
        return self

    def get_entities_vocabulary(self):
        return self.entities_value_vocabulary + self.entities_label_vocabulary

    def __is_stop_token(self, token):
        return (token.is_stop or
                token.is_punct or
                token.is_space or
                token.is_digit or
                token.text in self.addion_stopwords or
                token.lemma_ in self.stoplemma)

    def transform(self, docs, y=[], **kwargs):

        def non_stop_tokenize(document):
            return [{'token': token, 'lemma': token.lemma_} for token in document
                    if not self.__is_stop_token(token)
                    ]

        def non_stop_non_envs_tokenize(document):
            return [{'token': token, 'lemma': token.lemma_} for token in document
                    if not self.__is_stop_token(token)
                    and token.ent_iob_ == 'O'
                    ]

        if self.entities is None:
            tokenize = non_stop_tokenize
        else:
            tokenize = non_stop_non_envs_tokenize

            columns = self.get_entities_vocabulary()
            ents_count_df = pd.DataFrame(np.zeros((len(docs), len(columns))), columns=columns)

        res = []

        for doc_idx, doc in enumerate(docs):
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
                # ((the value of columns it was grouped by,...), dataFrame or iterable (if demention =1) corresponding the columns values)
                # ((lemma,), [token1, token2, ...])
                lemma = group[0]
                group_data = group[1]
                if group_data['count'].iloc[0] < self.word_doc_frequency:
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

            # count entities in the doc (with labels contained in self.entities)
            if self.entities:
                # count entities along with their values
                ents_counter = defaultdict(int)
                for e in doc.ents:
                    if (e.text, e.label_) in self.entities_value_vocabulary:
                        ents_counter[(e.text, e.label_)] += 1
                ents_count_df.loc[doc_idx, ents_counter.keys()] = ents_counter.values()

                # count entities only by their labels
                ents_counter = defaultdict(int)
                for e in doc.ents:
                    if e.label_ in self.entities_label_vocabulary:
                        ents_counter[e.label_] += 1
                ents_count_df.loc[doc_idx, ents_counter.keys()] = ents_counter.values()

        if self.entities:
            res = np.concatenate((res, ents_count_df), axis=1)
        else:
            res = np.array(res)
        return res

    def fit_transform(self, docs, y=[], **kwargs):
        return self.fit(docs, y, **kwargs).transform(docs, y, **kwargs)

class CommonWordsCount(BaseEstimator):
    """
    transforms nlp Doc into a vector of its most common tokens.
    Data for fit, transform is a set of nlp documents

     nlp_model -- a trained nlp model

    addion_stopwords: list, default None -- list of words which will be considered as stopwords during transformation
    in addition to stop tokens  defined in given nlp documents.

    stoplemma: list, default None -- a token will be considered as a stopword during transformation if its lemma is in the list.
    entities: list, default None -- list of strings defining spacy label of entities to add to features.
     If None (default) the transform method will not take into account entities.

    num_commons: int, default 7 -- number of most common tokens to consider during transformation.

    word_doc_frequency: int, default 2 -- min frequency of words in a document to consider as a common token.

    ent_doc_frequency: int, default 2 -- min frequency of entities in a document to add it to entities vocabulary.
    """
    def __init__(self, nlp_model, addion_stopwords=None, stoplemma=None, entities=None, num_commons=7, word_doc_frequency=2, ent_doc_frequency=2):
        try:
            self.addion_stopwords = hlr.list_or_none(addion_stopwords)
        except ValueError:
            raise ValueError('addion_stopwords must be None or iterable')
        try:
            self.stoplemma = hlr.list_or_none(stoplemma)
        except ValueError:
            raise ValueError('stoplemma must be None or iterable')

        self.nlp_model = nlp_model
        self.entities = entities
        self.num_commons = num_commons

    def fit(self, docs, y=[], **kwargs):
        return self

    def __is_stop_token(self, token):
        return (token.is_stop or
                token.is_punct or
                token.is_space or
                token.is_digit or
                token.text in self.addion_stopwords or
                token.lemma_ in self.stoplemma)

    def transform(self, docs, y=[], **kwargs):
        import collections

        def non_stop_tokenize(document):
            return [{'token':token, 'lemma': token.lemma_} for token in document
                    if not self.__is_stop_token(token)
                    ]

        def non_stop_non_envs_tokenize(document):
            return [{'token':token, 'lemma': token.lemma_} for token in document
                    if not self.__is_stop_token(token)
                    and token.ent_iob_ == 'O'
                    ]
        if self.entities is None:
            tokenize = non_stop_tokenize
        else:
            tokenize = non_stop_non_envs_tokenize
        res = []
        for doc in docs:
            tokens = pd.DataFrame(tokenize(doc))
            # get vectors of most commot lemmas in the doc
            tokens['count'] = tokens.groupby('lemma').transform(lambda group: group.count())
            tokens.sort_values(by=['count'], ascending=False, inplace=True)
            counter = 0
            idx = 0
            row = tokens.iloc[0]
            lemma = tokens['lemma'].iloc[0]
            vectors = []

            while counter < self.num_commons and tokens.iloc[idx]['count'] > 1 and idx < tokens.shape[0]:
                while row['lemma'] == lemma and row['token'].text != row['lemma']:
                    idx += 1
                    row = tokens.iloc[idx]
                # break while because row['lemma'] != lemma:
                if row['lemma'] != lemma:
                    vectors.append((lemma, self.nlp_model(lemma).vector))
                else:   # break while because we have found row['token'].text == row['lemma']:
                    vectors.append((lemma,row['token'].vector))
                    idx += 1
                    while tokens.iloc[idx]['lemma'] == lemma:
                        idx += 1
                row = tokens.iloc[idx]
                lemma = row['lemma']
                counter += 1
            res.append(vectors)

        return res#np.array([[tuple_token[0] for tuple_token in collections.Counter(tokenize(doc)).most_common(self.num_commons)]for doc in docs])

    def fit_transform(self, docs, y=[], **kwargs):
        return self.fit(docs, y, **kwargs).transform(docs, y, **kwargs)
#most_common_words = [common_word[0]
#                     for common_words_tuple in X_train['most_common_non_stop_words']
#                     for common_word in common_words_tuple[0] if common_word[1] > 1]
#print('---------- common words with length >=2 --------------')
#print({w for w in most_common_words if len(w) <= 2}, '\n')
#print('---------- a common word : number of articles which have the word --------------')
#print(collections.Counter(most_common_words))
#print()
#article_frequency_limit = 4
#most_common_words = [word for word, frequency in collections.Counter(most_common_words).items() if
#                     frequency > article_frequency_limit]