from pymongo import MongoClient 
import pandas as pd

# content the database
client = MongoClient("mongodb://localhost:27017/")
db = client["supply_chain_db"]
collection = db["sales_data"]

df = pd.read_csv("D:\\sales\\supply_chain_data_updated.csv")

# every rows in mongo db is dictionery 
data = df.to_dict(orient="records") 

collection.delete_many( {}) # it will delete every thing
collection.insert_many(data)


