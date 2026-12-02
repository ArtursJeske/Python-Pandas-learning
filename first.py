import pandas as pd

data = {
    "name": ["Alice", "Bob", "Charlie", "David"],
    "age": [25, 35, 22, None],
    "city": ["Rīga", "Oslo", "Rīga", None],
}

df = pd.DataFrame(data)

#print(df)
#print(df["age"])
#print(df["age"].mean())
#print(df["age"].sum())
print(len(df))
print(df["age"].count())

