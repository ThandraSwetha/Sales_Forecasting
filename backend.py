from fastapi import FastAPI 
from pydantic import BaseModel 
from pymongo import MongoClient 
from prophet import Prophet
import pandas as pd 
import json 
from transformers import pipeline 

client = MongoClient("mongodb://localhost:27017/")
database = client["supply_chain_db"]
collection = database["sales_data"]

sentiment_analyzer = pipeline("sentiment-analysis")

app = FastAPI()

@app.get("/forecast/{product_id}")
def forecasting(product_id: str):
    data = list(collection.find({"product_id": product_id}))
    if not data:
        return {"error": "Product ID Not Found"}
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df_prf = df[["date", "sales_quantity"]].rename(columns={"date": "ds", "sales_quantity": "y"})

    model = Prophet()
    model.fit(df_prf)

    future = model.make_future_dataframe(periods=30)
    forecast = model.predict(future)

    result = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(30)

    return json.loads(result.to_json(orient="records", date_format="iso"))

@app.get("/inventory/{product_id}")
def inventory(product_id: str):
    data = list(collection.find({"product_id": product_id}))
    if not data:
        return {"error": "Onnum ella poda"}

    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    df_prf = df[["date", "sales_quantity"]].rename(columns={"date": "ds", "sales_quantity": "y"})

    model = Prophet()
    model.fit(df_prf)

    future = model.make_future_dataframe(periods=30)
    forecast = model.predict(future)

    lead_days = 5
    next_30d = forecast.tail(30)
    safety_stock = next_30d["yhat"].std() * 1.65
    avg_daily = next_30d["yhat"].mean()
    cur_qua = int(df.iloc[-1]["inventory_level"])
    rsp = (avg_daily * lead_days) + safety_stock
    needed_qua = rsp - cur_qua 
    reorder_que = max(0, needed_qua)

    return {
        "Product Id": product_id,
        "Current Quantity": cur_qua,
        "Daily Avg": avg_daily,
        "Reorder Quantity": reorder_que
    }

class TextInput(BaseModel):
    text: str

@app.post("/analysis")
def analysis(inp: TextInput):
    result = sentiment_analyzer(inp.text)
    label = result[0]['label']
    if label == "POSITIVE":
        fd = "The stock demand is acheived"
    elif label == "NEGATIVE":
        fd = "The stock is insufficient"
    else:
        fd = "keep monitoring"

    return {
        "text": inp,
        "Sentiment": label,
        "Statement": fd
    }
# from fastapi import FastAPI 
# from pydantic import BaseModel 
# from pymongo import MongoClient 
# from prophet import Prophet 
# import pandas as pd 
# import json 
# from transformers import pipeline 

# # conect your Mongo DB
# client = MongoClient("mongodb://localhost:27017/")
# db = client["supply_chain_db"]
# collection = db["sales_data"]

# sentiment_analyzer = pipeline("sentiment-analysis")
# app = FastAPI() 

# @app.get('/')
# def root_msg():
#     return {"Hello" : "Welcome"}

# @app.get("/forecast/{product_id}") 
# def forecasting(product_id:str):
#     data = list(collection.find({"product_id":product_id})) # each and every records stored in dictionery 
#     if not data:
#         return {"error":"product ID not found"}
    
#     # inputs shoild have ds
#     # arema or profits excepts inputs in dates
#     df = pd.DataFrame(data) # convet the datset into dataframe 
#     df["date"] =pd.to_datetime(df["date"]) # str of date convert into date  
#     df_prf = df[["date","sales_quantity"]].rename(columns={"date":"ds","sales_quantity":"y"}) # rename 
#     model=Prophet() # call the prophet model 
#     model.fit(df_prf) # fitting the model 

#     # for prediction 
#     # in normal models we will write it has predict  , but here we use make_future_dataframe
#     future = model.make_future_dataframe(periods=30) # if u mention that periods = 30 ,mense it is for next 30 days
#     forecast = model.predict(future) 
#     # yhat--> upperlevel , xhat --> lower level 
#     # prediction ---> yhat
#     result = forecast[["ds","yhat","yhat_lower","yhat_upper"]].tail(30) 
#     return json.load(result.to_json(orient="records",date_format="iso")) # iso--> date comes in the form indian time 


# @app.get("/inventory/{product_id}")
# def inventory(product_id:str):
#     data = list(collection.find({"product_id":product_id}))
#     if not data:
#         return {"error":"Product id is not found"}
#     df= pd.DataFrame(data) 
#     df["date"] = pd.to_datetime(df["date"])
#     rename = df[["date","sales_quanity"]].rename(columns= {"date":"d","sales_quanity":"s"})
#     model = Prophet()
#     model.fit(rename)
#     future = model.make_future_dataframe(periods=30) # if u mention that periods = 30 ,mense it is for next 30 days
#     forecast = model.predict(future)
   
#    # order to how manydatys it will come is tht lead_days 
#     # safty stock should always in between the yhat upper and lower 
#     # next calculate average for every day
#     lead_days = 5
    
#     next_30d = forecast.tail(30)
#     safety_stock =  next_30d["yhat"].std()*1.65 # std --> standard deviation
#     avg_daily=next_30d["yhat"].mean()
#     current_quantity = int(df.iloc[-1]["inventory_level"]) # to get particular product last one 
#     rsp = (avg_daily*lead_days)+safety_stock # restorying quantity 
#     needed_quantity =  rsp-current_quantity 
#     reorder_quantity = max(0,needed_quantity) # using ternaery , if 

#     return {
#         "Product Id":product_id,
#         "Current Quantity":current_quantity,
#         "Daily Avg": avg_daily,
#         "Reorder Quantity":reorder_quantity
#     }


# @app.post("/analysis") 
# def analysis(text:str):
#     # pass this inde the pipline 
#     result = sentiment_analyzer(text)
#     label=result[0]['label']
#     if label == "POSTIVE":
#         fd = "The Stock demand is achieved"
#     elif label == "NEGATIVE":
#         fd = "The Stock is Insuffient"
#     else:
#         fd = "Keep Monitoring"

#     return {
#         "text":text,
#         "Sentiment":label,
#         "Statement":fd 
#     }

