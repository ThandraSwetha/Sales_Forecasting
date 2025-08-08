import streamlit as st
import pandas as pd
import requests
import plotly.express as pl 

st.set_page_config(page_title="sales forcast",layout="wide")
st.title("Sales Forecasting")
# creation of tabs 
tab1,tab2,tab3 = st.tabs(["Forecasting", "Inventory", "Sentiment Analysis"])
with tab1:
    st.header("Future Forecasting")
    prdid = st.text_input("Enter the Product ID:")
    submit = st.button("Get the Forecasting")
    if submit:
        response = requests.get(f"http://127.0.0.1:8000/forecast/{prdid}")
        if response.status_code == 200:
            df = pd.DataFrame(response.json())
            st.success("Data Was successfully loaded and Waiting for Forecasting") 
            grp = pl.line(df,x="ds",y="yhat",title="Next 30days Forecasting")
            st.plotly_chart(grp)
            st.dataframe(df)
        else:
            st.write("Not there in db")

with tab2:
    st.header("Inventory Details ")
    prdid = st.text_input("Enter the Product ID")
    if(st.button("Give Inventory Details")):
        res = requests.get(f"http://127.0.0.1:8000/inventory/{prdid}")
        response=res.json()
        st.write(f"Product_Id : {prdid}")
        st.write("Current Quantity : ",response["Current Quantity"])
        st.write("Daily Average : ",response["Daily Avg"])
        st.write("Reorder Requriment : ",response["Reorder Quantity"])

with tab3:
    st.header("Sentiment Analysis")
    text = st.text_input("Enter text")
    if st.button("Submit"):
        res = requests.post("http://127.0.0.1:8000/analysis", json={"text":text})
        if res.status_code == 200:
            # res = requests.post("http://127.0.0.1:8000/analysis", json={"text": prdid})
            response = res.json()
            st.write("Text : ", response.get("text",text))
            st.write("Sentiment : ", response.get("Sentiment","N/A"))
            st.write("Statement : ", response.get("Statement","N/A"))
        else:
            st.write("In Valid input")
            


