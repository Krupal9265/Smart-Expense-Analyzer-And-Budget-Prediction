import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import r2_score, mean_absolute_error
import numpy as np

def train_linear_model(monthly_expense):
    """
    Train Linear Regression model on monthly expense data
    and return prediction + metrics
    """

    # Safety check
    if monthly_expense is None or len(monthly_expense) < 2:
        return None, 0, [], 0, 0

    # Create index for training
    monthly_expense = monthly_expense.copy()
    monthly_expense["Index"] = range(len(monthly_expense))

    # Features and target
    X = monthly_expense[["Index"]]
    y = monthly_expense["Amount"]

    # Initialize model
    model = LinearRegression()

    # Train model
    model.fit(X, y)

    # Predict next month
    next_index = [[len(monthly_expense)]]
    prediction = model.predict(next_index)[0]

    # Predict existing values
    y_pred = model.predict(X)

    # Evaluation metrics
    r2 = r2_score(y, y_pred)
    mae = mean_absolute_error(y, y_pred)

    return model, prediction, y_pred, r2, mae