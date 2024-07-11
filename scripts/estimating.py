def grid_search_estimator(Hestimator,xs,ys,parameters, n_folds=10, scoring='accuracy' ): 
    '''
    creates and fit GridSearchCV with the given estimator (`Hestimator`) and parameters.
    n_folds - number of folds for KFold model, default is 10
    scoring - scoring function, default is 'accuracy'
    '''
    #print("--estimator:",Hestimator)
    #print("--parameters:",parameters)
    from sklearn.model_selection import StratifiedKFold, GridSearchCV
    cv = StratifiedKFold(n_splits=n_folds, shuffle=True)
    grid_search = GridSearchCV(
        estimator=Hestimator,
        param_grid=parameters,
        cv=cv, 
        scoring=scoring, 
        n_jobs=-1,
        return_train_score=True,
    )
    grid_search.fit(xs, ys)
    return grid_search

def select_best_grid_search_estimator(xs, ys, estimators, n_folds=10, scoring='accuracy'):
    '''
    runs grid search for the given list of dict like
    {'name':<estimator name(for output purpose)>, 'estimator':<exemplar of an estimator>, 'params':<params for grid search> }
    estimators 
    returns the list of those estimatorswith 
    '''

    for estimator in estimators:
        print("\n>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>>> ")
        print("\n=== grid searching that one  ===\n", estimator['name'],"\n  parametrs:\n  ", estimator['params'])
        grid_searched = grid_search_estimator(estimator['estimator'], xs, ys, estimator['params'], n_folds=n_folds, scoring = scoring)# grid_search_estimator(xs,ys)
        print("\n=== finsihed with === ")
        print("\n  Score : ", grid_searched.best_score_)
        print("\n  Params : \n", grid_searched.best_params_)
        print("\n<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<< ")
        
        estimator["best"] = grid_searched.best_estimator_
        estimator["best_params"] = grid_searched.best_params_
            
    return estimators