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