import pandas as pd

df = pd.read_csv("data/sessions.csv")

print("=" * 70)
print("Shape")
print(df.shape)

print("\nColumns")
print(df.columns.tolist())

print("\nFirst Five Rows")
print(df.head())

print("\nMissing Values")
print(df.isnull().sum())

print("\nStatus Distribution")
print(df["status"].value_counts())

print("\nFailure Distribution")
print(df["failure_reason"].value_counts())

print("\nStatistics")
print(df.describe(include="all"))