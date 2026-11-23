#library imports
import pandas as pd

#file reading 
df = pd.read_csv("CarPrice_Assignment.csv")
df.head()
df.info()

#droping useless columns
df = df.drop(['car_ID', 'CarName'], axis=1)

#convert text categories into numbers
df = pd.get_dummies(df, drop_first=True)

#Train–Test Split
from sklearn.model_selection import train_test_split
X = df.drop('price', axis=1)
y = df['price']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)


#Train - Linear Regression
from sklearn.linear_model import LinearRegression
model = LinearRegression()
model.fit(X_train, y_train)

# Predictions & Scores
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

y_pred = model.predict(X_test)
print("MAE:", mean_absolute_error(y_test, y_pred))
print("MSE:", mean_squared_error(y_test, y_pred))
print("R2 Score:", r2_score(y_test, y_pred))
