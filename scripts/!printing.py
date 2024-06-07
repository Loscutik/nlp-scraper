def print_info(df, name):
        
    print(f'===infomation about {name} dataset===\n')
    print(df.info())
    print('-------------------------------------------------------------------')
    print(df.describe())
    print('-------------------------------------------------------------------')
    print('Unique values:\n')
    print(df.nunique())
    print('===================================================================\n')

from scripts.vectorize import CommonTokensVectorizer
c = CommonTokensVectorizer()