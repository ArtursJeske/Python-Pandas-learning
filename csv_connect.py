import pandas as pd

df = pd.read_csv("sales.csv")

print(df.head())
#df.info()

#print(df.isna().sum())

df["revenue"] = df["units"] * df["price"]
print(df)

#print(df["revenue"].sum())

#coffee = df[df["product"] == "Coffee"]
#print(coffee)

#tallin = df[df["region"] == "Tallinn"]
#print(riga["revenue"].sum())

#print(df[df["region"] == "Tallinn"]["revenue"].sum())
#print(riga["revenue"].sum())

#print(df["region"] == "Tallinn")

#tallinn = df[df["region"] == "Tallinn"]
#print(tallinn)

#print(len(df))

df["price_no_vat"] = (df["price"] / 1.21).round(2)
print(df)