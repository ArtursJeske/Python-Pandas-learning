import pandas as pd

pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", None)

#df = pd.read_csv("data_files/sales.csv")
df = pd.read_excel("data_files/cafe.xlsx")



#print(df.head())
#print(df.describe())
#df.info()

#print(df.isna().sum())

#df["revenue"] = df["units"] * df["price"]
#print(df)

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

#df["price_no_vat"] = (df["price"] / 1.21).round(2)
#print(df)

result = store_id = df[df["product_id"] == 102]
result.to_excel("data_files/product_102_stores.xlsx", index= False)
#print(store_id.to_string())

#print(df.loc[df["product_id"] == 102, "store_id"])