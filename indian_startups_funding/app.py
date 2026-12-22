import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="StartUp Analysis",layout='wide')
from pathlib import Path

# Get the directory where app.py is located
current_dir = Path(__file__).parent
csv_path = current_dir / "data" / "startup_cleaned.csv"

df = pd.read_csv(csv_path)

df['date'] = pd.to_datetime(df['date'])
df['year'] = df['date'].dt.year
df['month'] = df['date'].dt.month



def load_overall_analysis():
    st.title("Overall Analysis")
    col1,col2,col3,col4=st.columns(4)
    with col1:
        st.metric("Sum of All Investments (Rs.)",f"{round(df['amount'].sum())}Cr")
    with col2:
        st.metric("Max. Investment of All Time (Rs.)",f"{round(df.groupby('startup')['amount'].max().sort_values(ascending=False).head(1).values[0])}Cr")
    with col3:
        st.metric("Avg. Investment Per Startup (Rs.)",f"{round(df.groupby('startup')['amount'].sum().mean())}Cr")
    with col4:
        st.metric("Total Funded Startups (Till Date)",df['startup'].nunique())

    st.subheader("MoM Investment Graph")
    option = st.selectbox("Select One",["Total Amount","No. of Investments"])
    if option=="No. of Investments":
        temp = df.groupby(['year','month'])['amount'].count().reset_index()
    else:
        temp = df.groupby(['year','month'])['amount'].sum().reset_index()
    temp['m_year'] = (temp['month'].astype(str)+"-"+temp['year'].astype(str))
    fig,ax = plt.subplots()
    ax.plot(temp.drop(columns=['year','month']).set_index('m_year'))
    st.pyplot(fig)


def load_investor_details(investor):
    st.title(investor)
    #load recent 5 investments of investor
    st.subheader("Most Recent Investments")
    last_5_investments = df[df['investor'].str.contains(investor)][['date','startup','industry','city','round','amount']].head()
    st.dataframe(last_5_investments)

    #load biggest 2 investments
    col1,col2 = st.columns(2)
    investor_startup_sum_df = df.groupby(['investor','startup'])['amount'].sum().reset_index()
    investor_startup_sum_df = investor_startup_sum_df[investor_startup_sum_df['investor'].str.contains(investor)].sort_values(by='amount',ascending=False).head()
    with col1:
        st.subheader("Biggest Investments")
        fig,ax = plt.subplots()
        ax.bar(data=investor_startup_sum_df,x='startup',height='amount')
        plt.xlabel("\nStartup Name")
        plt.title("Biggest Investments Graph")
        plt.ylabel("Rupees (in CR)")
        st.pyplot(fig)
    with col2:
        st.subheader("Top Sector-Wise Investments")
        temp = df[df['investor'].str.contains(investor)].groupby('industry')['amount'].sum().head()
        fig,ax = plt.subplots()
        ax.pie(x=temp.values,labels=temp.index,autopct="%0.01f%%")
        plt.title(f"Sector-Wise Investments of {investor}")
        st.pyplot(fig)

    st.subheader("YoY Investment Graph")
    
    temp = df[df['investor'].str.contains(investor)].groupby('year')['amount'].sum()
    fig,ax = plt.subplots()
    ax.plot(temp)
    st.pyplot(fig)

st.sidebar.title("Startup Funding Analysis")
option = st.sidebar.selectbox("Select One",['Overall Analysis','Investor'])

if option=="Overall Analysis":
        load_overall_analysis()
# elif option=="StartUp":
#     st.title("StartUp Analysis")
#     st.sidebar.selectbox("Select Startup",sorted(df['startup'].unique()))
#     btn1 = st.sidebar.button("Find StartUp Details")
else:
    investor_selected = st.sidebar.selectbox("Select Investor",sorted(set(df['investor'].str.split(",").sum())))
    btn1 = st.sidebar.button("Find Investor Details")
    if btn1:
        load_investor_details(investor_selected)