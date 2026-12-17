import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.metrics import accuracy_score

from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

import matplotlib.pyplot as plt
import seaborn as sns



# Read Data:
def read_data(train="train.csv", test="test.csv"):
    df_train = pd.read_csv(train)
    df_test = pd.read_csv(test)

    print(df_train.head())

    return df_train, df_test


def report_missing_values(df, title="Dataset"):
    missing_values = df.isnull().sum()
    missing_values = missing_values[missing_values > 0]

    if not missing_values.empty:
        plt.figure(figsize=(10, 6))

        sns.barplot(x=missing_values.index, y=missing_values.values, color="steelblue")

        plt.xticks(rotation=90)
        plt.xlabel("Features")
        plt.ylabel("Missing Values")
        plt.title(f"Missing Values - {title}")

        plt.tight_layout()
        plt.show()

    else:
        print("No missing values found.")


def handle_missing_values(df, fill_values=None):
    df = df.copy()

    # Calculate missing-value replacements if none were provided
    if fill_values is None:

        fill_values = {}

        # Calculate averages
        fill_with_average = ["Age", "Fare"]

        for col in fill_with_average:
            if col in df.columns:
                fill_values[col] = df[col].mean()

        # Calculate most common values
        fill_with_most_common = ["Embarked"]

        for col in fill_with_most_common:
            if col in df.columns:
                mode = df[col].mode()

                if not mode.empty:
                    fill_values[col] = mode[0]

    # Apply missing-value replacements
    df = df.fillna(fill_values)

    return df, fill_values


def feature_engineering(df):
    df = df.copy()

    # Create child feature
    df["IsChild"] = (df["Age"] < 16).astype(int)

    # Calculate family size
    df["FamilySize"] = df["SibSp"] + df["Parch"] + 1

    # Check if passenger is alone
    df["IsAlone"] = (df["FamilySize"] == 1).astype(int)

    return df


def encode_features(df):
    df = df.copy()

    # Convert text to numbers for sex
    df["Sex"] = df["Sex"].map({
        "male": 0,
        "female": 1
    })

    # Convert text to numbers for embarked
    # df["Embarked"] = df["Embarked"].map({
    #     "S": 0,
    #     "C": 1,
    #     "Q": 2
    # })

    # One hot encode Embarked
    df = pd.get_dummies(df, columns=["Embarked"], dtype=int)

    return df


def prepare_features(df, target_column, cols_to_use=None):


    y = df[target_column]

    if cols_to_use is None:
        cols_to_use = df.columns.drop(target_column)

    X = df[cols_to_use].copy()

    return X,y


def split_data(X, y, test_size, random_state, stratify=None):

    train_X, val_X, train_y, val_y = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=stratify
    )

    return train_X, val_X, train_y, val_y


def create_random_forest(train_X=None, train_y=None, val_X=None, val_y=None):

    # Forest Model Testing:
    # Random Forest parameter options
    # n_estimators = [100, 200, 300, 500]
    # max_depth = [3, 5, 7, 10, None]
    # min_samples_split = [2, 4, 6, 8, 10]
    # min_samples_leaf = [1, 2, 3, 4]
    #
    # best_accuracy = 0
    # best_params = {}
    #
    # for ne in n_estimators:
    #     for md in max_depth:
    #         for mss in min_samples_split:
    #             for msl in min_samples_leaf:
    #
    #                 forest_model = RandomForestClassifier(
    #                     n_estimators=ne,
    #                     max_depth=md,
    #                     min_samples_split=mss,
    #                     min_samples_leaf=msl,
    #                     random_state=0,
    #                     n_jobs=-1
    #                 )
    #
    #                 forest_model.fit(train_X, train_y)
    #
    #                 preds = forest_model.predict(val_X)
    #
    #                 accuracy = accuracy_score(val_y, preds)
    #
    #                 print(
    #                             f"Tested: n_estimators={ne}, "
    #                             f"max_depth={md}, "
    #                             f"min_samples_split={mss}, "
    #                             f"min_samples_leaf={msl},"
    #                             f"Accuracy: {accuracy:.4f}"
    #                         )
    #
    #                 if accuracy > best_accuracy:
    #                     best_accuracy = accuracy
    #                     best_params = {
    #                         'n_estimators': ne,
    #                         'max_depth': md,
    #                         'min_samples_split': mss,
    #                         'min_samples_leaf': msl,
    #                     }
    #
    # print("Best accuracy:", best_accuracy)
    # print("Best parameters:", best_params)
    #
    # forest_model = RandomForestClassifier(
    #     **best_params,
    #     random_state=0,
    #     n_jobs=-1
    # )
    #
    # forest_model.fit(train_X, train_y)


    # Random Forest Model
    forest_model = RandomForestClassifier(
        n_estimators=300,
        max_depth=3,
        min_samples_split=10,
        min_samples_leaf=1,
        random_state=0,
        n_jobs=-1
    )

    return forest_model


def create_xgboost(train_X=None, train_y=None, val_X=None, val_y=None):


    # XGBoost Model Training:
    # xgboost parameter options
    # n_estimators = [100, 200, 300, 500]
    # learning_rate = [0.01, 0.05, 0.1, 0.2]
    # max_depth = [3, 5, 7, 10, None]
    # colsample_bytree = [0.4, 0.6, 0.8, 1.0]
    # min_child_weight = [1, 2, 3, 5]
    # reg_lambda = [0.1, 0.5, 1, 5, 10]
    #
    # best_accuracy = 0
    # best_params = {}
    #
    # for ne in n_estimators:
    #     for lr in learning_rate:
    #         for md in max_depth:
    #             for cb in colsample_bytree:
    #                 for mcw in min_child_weight:
    #                     for rl in reg_lambda:
    #
    #                         xgb_model = XGBClassifier(
    #                             n_estimators=ne,
    #                             learning_rate=lr,
    #                             max_depth=md,
    #                             colsample_bytree=cb,
    #                             min_child_weight=mcw,
    #                             reg_lambda=rl,
    #                             random_state=0,
    #                             n_jobs=-1
    #                         )
    #
    #                         xgb_model.fit(train_X, train_y)
    #
    #                         preds = xgb_model.predict(val_X)
    #
    #                         accuracy = accuracy_score(val_y, preds)
    #
    #                         print(
    #                             f"Tested: n_estimators={ne}, "
    #                             f"learning_rate={lr}, "
    #                             f"max_depth={md}, "
    #                             f"colsample_bytree={cb}, "
    #                             f"min_child_weight={mcw}, "
    #                             f"reg_lambda={rl} "
    #                             f"Accuracy: {accuracy:.4f}"
    #                         )
    #
    #                         if accuracy > best_accuracy:
    #                             best_accuracy = accuracy
    #                             best_params = {
    #                                 'n_estimators': ne,
    #                                 'learning_rate': lr,
    #                                 'max_depth': md,
    #                                 'colsample_bytree': cb,
    #                                 'min_child_weight': mcw,
    #                                 'reg_lambda': rl
    #                             }
    #
    # print("Best accuracy:", best_accuracy)
    # print("Best parameters:", best_params)
    #
    # xgb_model = XGBClassifier(
    #     **best_params,
    #     random_state=0,
    #     n_jobs=-1
    # )
    #
    # xgb_model.fit(train_X, train_y)


    # xgboost model
    xgb_model = XGBClassifier(
        n_estimators=100,
        learning_rate=0.1,
        max_depth=7,
        colsample_bytree=0.4,
        min_child_weight=1,
        reg_lambda=5,
        random_state=0,
        n_jobs=-1
    )

    return xgb_model


def create_lightgbm(train_X=None, train_y=None, val_X=None, val_y=None):


    # Lightgbm Model Training:
    # lightgbm parameter options
    # n_estimators = [150, 200, 250, 300]
    # learning_rate = [0.05, 0.1]
    # num_leaves = [7, 10, 12, 15]
    # max_depth = [4, 5, 6]
    # min_child_samples = [10, 20, 30]
    # subsample = [0.5, 0.6, 0.7]
    # colsample_bytree = [0.3, 0.4, 0.5, 0.6]
    # reg_alpha = [0, 0.5, 1]
    # reg_lambda = [0.1, 0.5, 1]
    #
    # # n_estimators = [100, 200, 300, 500]
    # # learning_rate = [0.01, 0.05, 0.1, 0.2]
    # # num_leaves = [10, 20, 30, 40, 50]
    # # max_depth = [3, 5, 7, 10, None]
    # # min_child_samples = [10, 20, 30]
    # # subsample = [0.6, 0.8, 1.0]
    # # colsample_bytree = [0.2, 0.4, 0.6, 0.8, 1.0]
    # # reg_alpha = [0, 0.5, 1]
    # # reg_lambda = [0.1, 0.5, 1, 5, 10]
    #
    #
    # best_accuracy = 0
    # best_params = {}
    #
    # for ne in n_estimators:
    #     for lr in learning_rate:
    #         for nl in num_leaves:
    #             for md in max_depth:
    #                 for mcs in min_child_samples:
    #                     for s in subsample:
    #                         for cb in colsample_bytree:
    #                             for ra in reg_alpha:
    #                                 for rl in reg_lambda:
    #
    #                                     lgbm_model = LGBMClassifier(
    #                                         n_estimators=ne,
    #                                         learning_rate=lr,
    #                                         num_leaves=nl,
    #                                         max_depth=md,
    #                                         min_child_samples=mcs,
    #                                         subsample=s,
    #                                         colsample_bytree=cb,
    #                                         reg_alpha=ra,
    #                                         reg_lambda=rl,
    #                                         random_state=0,
    #                                         n_jobs=-1,
    #                                         verbosity=-1
    #                                     )
    #
    #                                     lgbm_model.fit(train_X, train_y)
    #
    #                                     preds = lgbm_model.predict(val_X)
    #
    #                                     accuracy = accuracy_score(val_y, preds)
    #
    #                                     print(
    #                                         f"tested: n_estimators={ne}, "
    #                                         f"learning_rate={lr}, "
    #                                         f"num_leaves={nl}, "
    #                                         f"max_depth={md}, "
    #                                         f"min_child_samples={mcs}, "
    #                                         f"subsample={s}, "
    #                                         f"colsample_bytree={cb}, "
    #                                         f"reg_alpha={ra}, "
    #                                         f"reg_lambda={rl}, "
    #                                         f"Accuracy: {accuracy:.4f}"
    #                                     )
    #
    #                                     if accuracy > best_accuracy:
    #                                         best_accuracy = accuracy
    #                                         best_params = {
    #                                             'n_estimators': ne,
    #                                             'learning_rate': lr,
    #                                             'num_leaves': nl,
    #                                             'max_depth': md,
    #                                             'min_child_samples': mcs,
    #                                             'subsample': s,
    #                                             'colsample_bytree': cb,
    #                                             'reg_alpha': ra,
    #                                             'reg_lambda': rl,
    #                                         }
    #
    # print("Best accuracy:", best_accuracy)
    # print("Best parameters:", best_params)
    #
    # lgbm_model = LGBMClassifier(
    #     **best_params,
    #     random_state=0,
    #     n_jobs=-1,
    #     verbosity=-1
    # )
    # lgbm_model.fit(train_X, train_y)



    # lightgbm model
    lgbm_model = LGBMClassifier(
        n_estimators=150,
        learning_rate=0.1,
        num_leaves=15,
        max_depth=6,
        min_child_samples=20,
        subsample=0.5,
        subsample_freq=1,
        colsample_bytree=0.4,
        reg_alpha=0.5,
        reg_lambda=1,
        random_state=0,
        n_jobs=-1,
        verbosity=-1
    )

    return lgbm_model


def create_ensemble(forest_model, xgb_model, lgbm_model):

    ensemble_model = VotingClassifier(
        estimators=[
            ('random_forest', forest_model),
            ('xgboost', xgb_model),
            ('lightgbm', lgbm_model)
        ],
        voting='soft'
    )

    return ensemble_model


def train_model(model, train_X, train_y):

    model.fit(train_X, train_y)

    return model


def evaluate_model(model, val_X, val_y):

    predictions = model.predict(val_X)

    accuracy = accuracy_score(val_y, predictions)

    print(f"Validation accuracy: {accuracy}")

    return accuracy


def prepare_test_data(df_test, train_columns, target_column):

    # Makes sure the train and test data have the same columns (hopefully)
    if target_column in df_test.columns:
        df_test = df_test.drop(columns=[target_column])

    # Check for missing columns
    missing_columns = set(train_columns) - set(df_test.columns)

    if missing_columns:
        raise ValueError(f"Missing columns in test data: {missing_columns}")

    # Ensure columns match training data
    df_test = df_test.reindex(columns=train_columns)

    return df_test


def make_predictions(model, X):

    predictions = model.predict(X)

    return predictions


def save_submission(df, predictions, id_column, target_column, filename="submission.csv"):

    # create submission dataframe
    submission = pd.DataFrame({
        id_column: df[id_column],
        target_column: predictions
    })

    # Save submission as csv
    submission.to_csv(filename, index=False)

    print(f"Saved {filename}")






def main():

    # Read data
    df_train, df_test = read_data(
        train="train.csv",
        test="test.csv"
    )

    # Report missing values
    report_missing_values(df_train, title="Training Data")
    report_missing_values(df_test, title="Test Data")

    # Fill missing values
    df_train, fill_values = handle_missing_values(df_train)

    df_test, _ = handle_missing_values(
        df_test,
        fill_values=fill_values
    )

    # Feature engineering
    df_train = feature_engineering(df_train)
    df_test = feature_engineering(df_test)

    # Feature encoding
    df_train = encode_features(df_train)
    df_test = encode_features(df_test)

    X, y = prepare_features(
        df_train,
        target_column="Survived",
        cols_to_use=[
            "Pclass",
            "Sex",
            "Age",
            "Fare",
            "Parch",
            "SibSp",
            "IsChild",
            "FamilySize",
            "IsAlone",
            "Embarked_C",
            "Embarked_Q",
            "Embarked_S"
        ]
    )

    train_X, val_X, train_y, val_y = split_data(
        X,
        y,
        test_size=0.2,
        random_state=0,
        stratify=y
    )


    # Models
    # Random forest parameter testing
    # forest_model = create_random_forest(train_X, train_y, val_X, val_y)
    # Random forest normal
    forest_model = create_random_forest()

    # Xgboost parameter testing
    # xgb_model = create_xgboost(train_X, train_y, val_X, val_y)
    # Xgboost normal
    xgb_model = create_xgboost()

    # Lightgbm parameter testing
    # lgbm_model = create_lightgbm(train_X, train_y, val_X, val_y)
    # xgboost normal
    lgbm_model = create_lightgbm()

    # Create ensemble model
    ensemble_model = create_ensemble(
        forest_model,
        xgb_model,
        lgbm_model
    )

    # Train ensemble model
    ensemble_model = train_model(
        ensemble_model,
        train_X,
        train_y
    )

    # Evaluate ensemble model
    evaluate_model(
        ensemble_model,
        val_X,
        val_y
    )


    # Prepare test data
    test_X = prepare_test_data(
        df_test,
        train_columns=X.columns,
        target_column="Survived"
    )

    # Make predictions
    test_predictions = make_predictions(
        ensemble_model,
        test_X
    )

    # Save submission
    save_submission(
        df_test,
        test_predictions,
        id_column="PassengerId",
        target_column="Survived",
        filename="submission.csv"
    )



if __name__ == "__main__":
    main()






"""
maybe check
https://www.kaggle.com/code/ankush87/titanic-top-8-with-xgboost#Model-Training
subsample
"""






