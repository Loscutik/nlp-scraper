def plot_feature_rate(df_train, df_test, feature, intervals, classes_column):
    '''
    cuts the given `feature` in df_train into bins using the given `intervals` and
    plots rate of `classes_column` along the `feature` and the rate of the `feature`.
    Classes must have values 0 and 1.
    It also plots the rate of the `feature` in the given  df_test.
    '''
    import pandas as pd

    feature_intervals = pd.cut(df_train[feature], intervals)
    surv_pivot_table = df_train.pivot_table(classes_column, index=feature_intervals, observed=False, aggfunc = ['mean', 'sum', 'count'])
    surv_pivot_table['f_rate'] = surv_pivot_table['count']/len(df_train[feature])
    
    ax = surv_pivot_table['mean'].plot.bar(title = f"Surviving by {feature}", color='powderblue')
    ax.scatter(x = surv_pivot_table.index.astype('str'), y =  surv_pivot_table['f_rate'], c = 'yellow')
    ax.legend([f'{feature} rate', f'Survived rate by {feature} interval'])
    
    df2_pivot_table = df_test.pivot_table(feature, index=feature_intervals, observed=False, aggfunc = 'count')
    df2_pivot_table['f_rate'] = df2_pivot_table[feature]/len(df_test[feature])
    surv_pivot_table['df2:count'] = df2_pivot_table[feature]
    surv_pivot_table['df2:f_rate'] = df2_pivot_table['f_rate']
    #print(surv_pivot_table)
    
    ax.scatter(x = df2_pivot_table.index.astype('str'), y = df2_pivot_table['f_rate'], c = 'red', marker='1')
    ax.legend([f'{feature} rate in set 1', f'{feature} rate in set 2', f'Survived rate by {feature} interval'])

def class_dependings_2_features(df_train, feature1, feature2, classes_column):
    '''
    A scatter plot of feature2(y) vs feature1(x) with color defined by classes in classes_column 
    '''
    import matplotlib.pyplot as plt
    import matplotlib.patches as ptch

    df = df_train[[feature1,feature2,classes_column]].dropna()
    fig, ax = plt.subplots(figsize=(12, 6))
    scatter = ax.scatter(df[feature1], df[feature2], c=df[classes_column], s=50, cmap='tab20b')
    ax.set_title(f"{classes_column} accross {feature1} and {feature2}")
    ax.set_xlabel(f'{feature1}')
    ax.set_ylabel(f'{feature2}')
    legend = ax.legend(*scatter.legend_elements(prop='colors'), loc='upper right', bbox_to_anchor=(1, 0.85), title=f'{classes_column}')
    ax.add_artist(legend)
