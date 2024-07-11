import numpy as np
import matplotlib.pyplot as plt
from sklearn.model_selection import LearningCurveDisplay
from helpers import is_iterable


def plot_learning_curves(X, y, estimators, ncols=3):
    count_params = {
        "X": X,
        "y": y,
        "train_sizes": np.linspace(0.1, 1.0, 5),  #it is the default value
        "cv": 10,
        "scoring": "roc_auc_ovr",
        "n_jobs": -1,
    }
    plot_params = {
        "line_kw": {"marker": "o"},
        #default=”fill_between” -The style used to display the score standard deviation around the mean score. If None, no representation of the standard deviation is displayed.
        "std_display_style": "fill_between",
        # The name of the score used to decorate the y-axis of the plot. It will override the name inferred from the scoring parameter.
        "score_name": "Score: ROC_AUC_ovr",
    }

    def plot(estimator, ax=None):
        # score_type is the type of score to plot. Can be one of "test", "train", or "both".
        LearningCurveDisplay.from_estimator(estimator, **count_params, score_type="both", **plot_params, ax=ax)
        if ax is None:
            plt.title(f'Learning curve of {estimator.__class__.__name__}')
        else:
            ax.set_title(f'Learning curve of {estimator.__class__.__name__}')

    if not is_iterable(estimators):
        plot(estimators)
    elif len(estimators) == 1:
        plot(estimators[0])
    else:
        nrows = len(estimators) // ncols
        if len(estimators) % ncols != 0:
            nrows += 1

        fig, ax = plt.subplots(nrows=nrows, ncols=ncols, figsize=(17, 5 * nrows), sharey=True)

        if nrows == 1:
            for idx, estimator in enumerate(estimators):
                plot(estimator,ax=ax[idx])
        else:
            for idx, estimator in enumerate(estimators):
                i = idx // ncols
                j = idx % ncols
                plot(estimator,ax=ax[i, j])
