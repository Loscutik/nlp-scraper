import collections
from consts import data_dir, period
import pandas as pd
import spacy


df = pd.read_csv(f'{data_dir}0.csv')
for i in range(1,period):
    df = pd.concat([df, pd.read_csv(f'{data_dir}{i}.csv')],ignore_index=True)

print(df.iloc[:5,:3])

# Check the version of the model
spaCy_version = spacy.__version__
print("spaCy version:", spaCy_version)

nlp = spacy.load("en_core_web_lg")

for article in df[['headline','text']]:
    print(article)
    #doc = nlp(df['headline'],'text'])







