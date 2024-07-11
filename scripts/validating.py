from helpers import list_or_none, is_iterable, is_subdict
import pandas as pd
import string
def get_validation_curve_scores(estimator, xs,ys, param_name, params_range,scoring="accuracy"):
    '''
    calculates the validation curve scores and
    returns the means for each parametr's ticks
    '''
    from sklearn.model_selection import validation_curve
    from sklearn.model_selection import StratifiedKFold
    import numpy as np

    train_scores, test_scores = validation_curve(estimator,
                                                xs,
                                                ys,
                                                param_name=param_name,
                                                param_range=params_range,
                                                scoring=scoring,
                                                cv = StratifiedKFold(n_splits=10, shuffle=True),
                                                n_jobs=-1) 

    return np.mean(train_scores, axis=1), np.mean(test_scores, axis=1)


def choose_best_vectorizers(prediction_results, tops=3, metric='accuracy', addition_metrics=None):
    """
    choose the vectorizers receiving the higher scores with a classifier.

    :param prediction_results: a DataFrame object, which consists of at least one column named after the desired metric. It can also contain columns with other metrics and any other data.
    :param tops: how many vectorizers to choose
    :param metric: the name of a column in the prediction_results to use as the measure while choosing a better vectorizer
    :param addition_metrics: a list of columns in the prediction_results.
    If there are better values for those metrics than they have for the tops best vectorizers, the vectorizers will be added to the result of the function.
    :return: the part of the prediction_results with the better values of the metric(s)
    """
    addition_metrics = list_or_none(addition_metrics)
    sorted = prediction_results.sort_values(metric, ascending=False)
    addion_rows = set()
    for add_m in addition_metrics:
        if add_m in sorted.columns:
            min_sc = sorted[add_m][:tops].min()
            for idx in range(tops, len(sorted)):
                if sorted[add_m].iloc[idx] > min_sc:
                    addion_rows.add(idx)

    if len(addion_rows) > 0:
        return pd.concat([sorted[:tops].copy(), sorted.iloc[list(addion_rows)]])
    else:
        return sorted[:tops].copy()


def cv_scores(best_params, cv_results, par_names=None):
    if par_names is None:
        par_names = best_params.keys()
    elif type(par_names) is string:
        return cv_scores_per_param(best_params, cv_results, par_names)
    elif is_iterable(par_names):
        pass
    else:
        raise (ValueError('par_names must be or string or a list of strings or None'))

    mean_scores = {}
    for par_name in par_names:
        mean_scores[par_name] = cv_scores_per_param(best_params, cv_results, par_name)
    return mean_scores


def cv_scores_per_param(best_params, cv_results, par_name):
    fixed = {key: val for key, val in best_params.items() if key != par_name}
    train_scores = []
    test_scores = []
    par_values = []
    for idx, candidate in enumerate(cv_results['params']):
        if is_subdict(fixed, candidate):
            try:
                if candidate[par_name] is None:
                    continue
                train_scores.append(cv_results['mean_train_score'][idx])
                test_scores.append(cv_results['mean_test_score'][idx])
                par_values.append(candidate[par_name])
            except KeyError:
                continue
    mean_scores = pd.DataFrame({'train': train_scores, 'test': test_scores}, index=par_values)
    return mean_scores