## Stage 1

### NLTKDecisionTreeClassifier
| vectorizer_name        |   accuracy |   roc_auc_ovo |   average_precision |   f1_macro |
|:-----------------------|-----------:|--------------:|--------------------:|-----------:|
| CountVectorizer-word   |   0.745578 |           nan |                 nan |   0.745737 |
| CountVectorizer-both   |   0.586395 |           nan |                 nan |   0.573288 |
| CountVectorizer-entity |   0.47483  |           nan |                 nan |   0.45471  |
### NLTKNaiveBayesClassifier
| vectorizer_name        |   accuracy |   roc_auc_ovo |   average_precision |   f1_macro |
|:-----------------------|-----------:|--------------:|--------------------:|-----------:|
| CountVectorizer-word   |   0.87619  |      0.749626 |            0.622539 |   0.873659 |
| CountVectorizer-both   |   0.844898 |      0.761278 |            0.62372  |   0.840297 |
| CountVectorizer-entity |   0.72381  |      0.769089 |            0.594422 |   0.72185  |
### SklearnDecisionTreeClassifier
| vectorizer_name             |   accuracy |   roc_auc_ovo |   average_precision |   f1_macro |
|:----------------------------|-----------:|--------------:|--------------------:|-----------:|
| DocumentVector              |   0.820408 |      0.926234 |            0.801551 |   0.816334 |
| CommonTokensVectorizer-both |   0.730612 |      0.898473 |            0.728304 |   0.724747 |
| CommonTokensVectorizer-word |   0.691156 |      0.859102 |            0.645832 |   0.68298  |
### SklearnRandomForestClassifier
| vectorizer_name             |   accuracy |   roc_auc_ovo |   average_precision |   f1_macro |
|:----------------------------|-----------:|--------------:|--------------------:|-----------:|
| DocumentVector              |   0.941497 |      0.995431 |            0.983695 |   0.941018 |
| CommonTokensVectorizer-both |   0.89932  |      0.988561 |            0.960324 |   0.89537  |
| CommonTokensVectorizer-word |   0.877551 |      0.982722 |            0.945786 |   0.874071 |
### SklearnKNeighborsClassifier
| vectorizer_name             |   accuracy |   roc_auc_ovo |   average_precision |   f1_macro |
|:----------------------------|-----------:|--------------:|--------------------:|-----------:|
| DocumentVector              |   0.937415 |      0.994519 |            0.980629 |   0.936114 |
| CommonTokensVectorizer-both |   0.844898 |      0.983249 |            0.949352 |   0.840784 |
| CommonTokensVectorizer-word |   0.8      |      0.967533 |            0.915122 |   0.791598 |
### SklearnSVC
| vectorizer_name             |   accuracy |   roc_auc_ovo |   average_precision |   f1_macro |
|:----------------------------|-----------:|--------------:|--------------------:|-----------:|
| DocumentVector              |   0.971429 |      0.99878  |            0.995466 |   0.971382 |
| CommonTokensVectorizer-both |   0.934694 |      0.992937 |            0.976549 |   0.933271 |
| CommonTokensVectorizer-word |   0.896599 |      0.986171 |            0.954837 |   0.89645  |
### SklearnLogisticRegression
| vectorizer_name             |   accuracy |   roc_auc_ovo |   average_precision |   f1_macro |
|:----------------------------|-----------:|--------------:|--------------------:|-----------:|
| DocumentVector              |   0.970068 |      0.998954 |            0.996048 |   0.970094 |
| CommonTokensVectorizer-both |   0.931973 |      0.990818 |            0.971784 |   0.931167 |
| CommonTokensVectorizer-word |   0.893878 |      0.984171 |            0.952181 |   0.890721 |
### SklearnGradientBoostingClassifier
| vectorizer_name             |   accuracy |   roc_auc_ovo |   average_precision |   f1_macro |
|:----------------------------|-----------:|--------------:|--------------------:|-----------:|
| DocumentVector              |   0.946939 |      0.995919 |            0.986348 |   0.946682 |
| CommonTokensVectorizer-both |   0.904762 |      0.988423 |            0.962608 |   0.90145  |
| CommonTokensVectorizer-word |   0.885714 |      0.985953 |            0.954133 |   0.882521 |
## Stage 2

### LogisticRegression
| vectorizer_name             | best_params                                     |   accuracy |   roc_auc_ovo |
|:----------------------------|:------------------------------------------------|-----------:|--------------:|
| DocumentVector              | {'C': 0.5, 'max_iter': 250, 'solver': 'lbfgs'}  |   0.972789 |      0.99899  |
| CommonTokensVectorizer-both | {'C': 0.05, 'max_iter': 250, 'solver': 'lbfgs'} |   0.92517  |      0.992016 |
### SVC
| vectorizer_name             | best_params                                                                      |   accuracy |   roc_auc_ovo |
|:----------------------------|:---------------------------------------------------------------------------------|-----------:|--------------:|
| DocumentVector              | {'C': 3, 'decision_function_shape': 'ovr', 'gamma': 'scale', 'kernel': 'linear'} |   0.971429 |      0.998802 |
| CommonTokensVectorizer-both | {'C': 3.5, 'decision_function_shape': 'ovo', 'gamma': 'scale', 'kernel': 'rbf'}  |   0.938776 |      0.993865 |
### RandomForestClassifier
| vectorizer_name             | best_params                                                          |   accuracy |   roc_auc_ovo |
|:----------------------------|:---------------------------------------------------------------------|-----------:|--------------:|
| DocumentVector              | {'min_samples_leaf': 1, 'min_samples_split': 2, 'n_estimators': 250} |   0.946939 |      0.995716 |
| CommonTokensVectorizer-both | {'min_samples_leaf': 2, 'min_samples_split': 2, 'n_estimators': 300} |   0.907483 |      0.988525 |
### GradientBoostingClassifier
| vectorizer_name             | best_params                                                 |   accuracy |   roc_auc_ovo |
|:----------------------------|:------------------------------------------------------------|-----------:|--------------:|
| DocumentVector              | {'learning_rate': 0.4, 'max_depth': 4, 'n_estimators': 100} |   0.946939 |      0.996692 |
| CommonTokensVectorizer-both | {'learning_rate': 0.4, 'max_depth': 5, 'n_estimators': 120} |   0.906122 |      0.989152 |
### standardscaler_logisticregression
| vectorizer_name             | best_params                                                                                                 |   accuracy |   roc_auc_ovo |
|:----------------------------|:------------------------------------------------------------------------------------------------------------|-----------:|--------------:|
| DocumentVector              | {'logisticregression__C': 0.2, 'logisticregression__max_iter': 250, 'logisticregression__solver': 'lbfgs'}  |   0.97415  |      0.999053 |
| CommonTokensVectorizer-both | {'logisticregression__C': 0.05, 'logisticregression__max_iter': 250, 'logisticregression__solver': 'lbfgs'} |   0.927891 |      0.992343 |
### standardscaler_svc
| vectorizer_name             | best_params                                                                                         |   accuracy |   roc_auc_ovo |
|:----------------------------|:----------------------------------------------------------------------------------------------------|-----------:|--------------:|
| DocumentVector              | {'svc__C': 2, 'svc__decision_function_shape': 'ovo', 'svc__gamma': 'auto', 'svc__kernel': 'rbf'}    |   0.968707 |      0.998908 |
| CommonTokensVectorizer-both | {'svc__C': 3.5, 'svc__decision_function_shape': 'ovr', 'svc__gamma': 'scale', 'svc__kernel': 'rbf'} |   0.942857 |      0.993796 |
### standardscaler_randomforestclassifier
| vectorizer_name             | best_params                                                                                                                                  |   accuracy |   roc_auc_ovo |
|:----------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------|-----------:|--------------:|
| DocumentVector              | {'randomforestclassifier__min_samples_leaf': 1, 'randomforestclassifier__min_samples_split': 2, 'randomforestclassifier__n_estimators': 300} |   0.946939 |      0.995562 |
| CommonTokensVectorizer-both | {'randomforestclassifier__min_samples_leaf': 1, 'randomforestclassifier__min_samples_split': 6, 'randomforestclassifier__n_estimators': 300} |   0.904762 |      0.988214 |
### standardscaler_gradientboostingclassifier
| vectorizer_name             | best_params                                                                                                                                     |   accuracy |   roc_auc_ovo |
|:----------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------|-----------:|--------------:|
| DocumentVector              | {'gradientboostingclassifier__learning_rate': 0.4, 'gradientboostingclassifier__max_depth': 3, 'gradientboostingclassifier__n_estimators': 120} |   0.952381 |      0.996815 |
| CommonTokensVectorizer-both | {'gradientboostingclassifier__learning_rate': 0.3, 'gradientboostingclassifier__max_depth': 4, 'gradientboostingclassifier__n_estimators': 120} |   0.915646 |      0.990386 |