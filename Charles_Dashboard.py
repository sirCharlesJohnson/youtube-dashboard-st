#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Dec 29 08:14:49 2026

@author: charlesjohnson
"""
#import libs
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime

st.set_page_config(
    page_title="YouTube Channel Performance Dashboard",
    layout="wide"
)


#define functions
def style_negative(v, props=''):
    """ Style negative values in dataframe"""
    try:
        return props if v < 0 else None
    except:
        pass
    
def style_positive(v, props='1'):
    """ Style positive values in dataframe"""
    try:
        return props if v > 0 else None
    except:
        pass
    
def audience_simple(country):
    """Show top countries"""
    if country == 'US':
        return 'USA'
    elif country == 'IN':
        return 'India'
    else:
        return 'Other'

#load data
 
def load_data():
    df_agg = pd.read_csv(r'Aggregated_Metrics_By_Video.csv').iloc[1:,:]
    df_agg_sub = pd.read_csv(r'Aggregated_Metrics_By_Country_And_Subscriber_Status.csv') 
    df_comments = pd.read_csv(r'All_Comments_Final.csv')
    df_time = pd.read_csv(r'Video_Performance_Over_Time.csv') 
    df_agg.columns= ["Video", "Video title", "Video publish time","Comments added", "Shares", "Dislikes", "Likes", "Subscibers Lost","Subscribers Gained", "RPM USD", "CPM USD", "Avg percentage viewed", "Avg view duration", "Views", "Watch time (hours)", "Subscribers", "Est Revenue", "Impressions", "Impression click-through rate (%)"]
    df_agg['CPM (USD)'] = df_agg['CPM USD'].fillna(df_agg['CPM USD'].median())
    df_agg["Video publish time"] = pd.to_datetime(df_agg['Video publish time'], format="%b %d, %Y")
    df_agg['Avg view duration'] = df_agg['Avg view duration'].apply(lambda x: datetime.strptime(x, '%H:%M:%S').time())
    df_agg['Avg_duration_sec'] = df_agg['Avg view duration'].apply(lambda x: x.second + x.minute*60 + x.hour*3600)
    df_agg['Engagement_ratio'] =  (df_agg['Comments added'] + df_agg['Shares'] +df_agg['Dislikes'] + df_agg['Likes']) /df_agg.Views
    df_agg['Views / sub gained'] = df_agg['Views'] / df_agg['Subscribers Gained']
    df_agg.sort_values('Video publish time', ascending = False, inplace = True)    
    df_time['Date'] = df_time['Date'].str.replace('Sept', 'Sep')
    df_time['Date'] = pd.to_datetime(df_time['Date'], format="%d %b %Y")
    df_time.sort_values('Date', ascending = False, inplace = True)
    return df_agg, df_agg_sub, df_comments, df_time

df_agg, df_agg_sub, df_comments, df_time, = load_data()

#engineer data
df_agg_diff = df_agg.copy()
metric_date_12mo = df_agg_diff['Video publish time'].max() - pd.DateOffset(months=12)
median_agg = df_agg_diff[df_agg_diff['Video publish time'] >= metric_date_12mo].median(numeric_only=True)
    
# Create differences from baseline
numeric_cols = np.array((df_agg_diff.dtypes == 'float64') | (df_agg_diff.dtypes == 'int64'))
num_col_names = df_agg_diff.columns[numeric_cols]
df_agg_diff[num_col_names] = (df_agg_diff[num_col_names].astype('float64') - median_agg).div(median_agg)

# Merge publish time into df_time and calculate days_published
df_time_diff = pd.merge(
    df_time,
    df_agg.loc[:, ['Video', 'Video publish time']],
    left_on='External Video ID',
    right_on='Video'
)
df_time_diff['days_published'] = (df_time_diff['Date'] - df_time_diff['Video publish time']).dt.days

# get 12 months of data ratheer than all data
date_12mo = df_agg['Video publish time'].max() - pd.DateOffset(months =12)
df_time_diff_yr = df_time_diff[df_time_diff['Video publish time'] >= date_12mo]

# get daily view data (first 30), median & percentiles 
views_days = pd.pivot_table(df_time_diff_yr,index= 'days_published',values ='Views', aggfunc = [np.mean,np.median,lambda x: np.percentile(x, 80),lambda x: np.percentile(x, 20)]).reset_index()
views_days.columns = ['days_published','mean_views','median_views','80pct_views','20pct_views']
views_days = views_days[views_days['days_published'].between(0,30)]
views_cumulative = views_days.loc[:,['days_published','median_views','80pct_views','20pct_views']] 
views_cumulative.loc[:,['median_views','80pct_views','20pct_views']] = views_cumulative.loc[:,['median_views','80pct_views','20pct_views']].cumsum()

## What metrics will be relevant?
## Difference form baseline
## Percent change by video

#build dashboard
add_sidebar = st.sidebar.selectbox(
    'Aggregate or Individual Video',
    ('Aggregate Metrics', 'Individual Video Analysis')
)


## Total picture
if add_sidebar == 'Aggregate Metrics':
    st.title("YouTube Channel Performance Dashboard")
    st.subheader("6-Month Median Performance vs. 12-Month Baseline")

    df_agg_metrics = df_agg[[
        'Video publish time', 'Views', 'Likes', 'Subscribers', 'Shares',
        'Comments added', 'RPM USD', 'Avg percentage viewed',
        'Avg_duration_sec', 'Engagement_ratio', 'Views / sub gained'
    ]]
    metric_date_6mo = df_agg_metrics['Video publish time'].max() - pd.DateOffset(months=6)
    metric_medians6mo = df_agg_metrics[df_agg_metrics['Video publish time'] >= metric_date_6mo].median(numeric_only=True)
    metric_medians12mo = df_agg_metrics[df_agg_metrics['Video publish time'] >= metric_date_12mo].median(numeric_only=True)

    col1, col2, col3, col4, col5 = st.columns(5)
    columns = [col1, col2, col3, col4, col5]

    count = 0
    for i in metric_medians6mo.index:
        with columns[count]:
            delta = (metric_medians6mo[i] - metric_medians12mo[i]) / metric_medians12mo[i]
            st.metric(
                label=i,
                value=round(metric_medians6mo[i], 1),
                delta="{:.2%}".format(delta)
            )
            count += 1
            if count >= 5:
                count = 0
    
## Total picture
if add_sidebar == 'Aggregate Metrics':
    st.subheader("Video Performance vs. 12-Month Baseline")
    metric_cols = [c for c in df_agg_metrics.columns if c != 'Video publish time']
    df_agg_diff_final = df_agg_diff[['Video title', 'Video publish time'] + metric_cols].copy()
    df_agg_diff_final['Video publish time'] = df_agg_diff_final['Video publish time'].dt.date

    # Format numeric columns as percentages
    numeric_cols_final = df_agg_diff_final.select_dtypes(include='number').columns
    df_to_pct = {col: '{:.1%}'.format for col in numeric_cols_final}

    # Style functions for negative (red) and positive (green) values
    def style_negative(v, props=''):
        return props if v < 0 else None

    def style_positive(v, props=''):
        return props if v > 0 else None

    st.dataframe(
        df_agg_diff_final.style
        .map(style_negative, props='color:red;', subset=numeric_cols_final)
        .map(style_positive, props='color:green;', subset=numeric_cols_final)
        .format(df_to_pct)
    )
    
## Individual video
if add_sidebar == 'Individual Video Analysis':
    # st.selectbox takes in a tuple so we need to make a tuple of all the videos
    st.title("Individual Video Analysis")
    videos = tuple(df_agg['Video title'])
    video_select = st.selectbox('Pick a Video:', videos)
    
    # Filter agg data for only the video selected by user
    agg_filtered = df_agg[df_agg['Video title'] == video_select]
    agg_diff_filtered = df_agg_diff[df_agg_diff['Video title'] == video_select]
    agg_sub_filtered = df_agg_sub[df_agg_sub['Video Title'] == video_select].copy()

    # Simplify the way the country is displayed in DF
    agg_sub_filtered['Country'] = agg_sub_filtered['Country Code'].apply(
        lambda x: 'USA' if x == 'US' else ('India' if x == 'IN' else 'Other')
    )
    agg_sub_filtered.sort_values('Is Subscribed', inplace=True)

    
    


    st.subheader("Video Performance vs. 12-Month Baseline")
    col1, col2, col3, col4, col5 = st.columns(5)
    columns = [col1, col2, col3, col4, col5]
    
    metric_cols = [
    'Views', 'Likes', 'Subscribers', 'Shares', 'Comments added',
    'RPM USD', 'Avg percentage viewed', 'Avg_duration_sec',
    'Engagement_ratio', 'Views / sub gained'
]

    count = 0
    for i in metric_cols:
        with columns[count]:
            val = agg_filtered[i].values[0]
            delta = agg_diff_filtered[i].values[0]
            st.metric(
                label=i,
                value=round(val, 1),
                delta="{:.2%}".format(delta)
            )
            count += 1
            if count >= 5:
                count = 0

    st.divider()
    
        
    agg_sub_filtered = df_agg_sub[df_agg_sub['Video Title'] == video_select].copy()
    agg_sub_filtered['Country'] = agg_sub_filtered['Country Code'].apply(
        lambda x: 'USA' if x == 'US' else ('India' if x == 'IN' else 'Other')
    )
    agg_sub_filtered.sort_values('Is Subscribed', inplace=True)
    
    # Chart 1: Subscriber vs. Non-Subscriber breakdown by country
    fig = px.bar(
        agg_sub_filtered,
        x='Views',
        y='Is Subscribed',
        color='Country',
        orientation='h',
        title='Views by Subscriber Status & Country'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Prep first 30 days time-series benchmark (20th, 50th, 80th percentiles)
    agg_time_filtered = df_time_diff[df_time_diff['Video Title'] == video_select].copy()
    first_30 = agg_time_filtered[agg_time_filtered['days_published'].between(0, 30)]
    first_30 = first_30.sort_values('days_published')
    
    views_days = pd.pivot_table(
        df_time_diff,
        index='days_published',
        values='Views',
        aggfunc=[
            np.mean,
            np.median,
            lambda x: np.percentile(x, 80),
            lambda x: np.percentile(x, 20)
        ]
    ).reset_index()
    views_days.columns = ['days_published', 'mean_views', 'median_views', '80pct_views', '20pct_views']
    views_days = views_days[views_days['days_published'].between(0, 30)]
    
    views_cumulative = views_days.loc[:, ['days_published', 'median_views', '80pct_views', '20pct_views']].copy()
    views_cumulative.loc[:, ['median_views', '80pct_views', '20pct_views']] = (
        views_cumulative.loc[:, ['median_views', '80pct_views', '20pct_views']].cumsum()
    )
    
    # Chart 2: Cumulative views over first 30 days vs. channel benchmarks
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=views_cumulative['days_published'],
        y=views_cumulative['20pct_views'],
        mode='lines',
        name='20th Percentile',
        line=dict(color='purple', dash='dash')
    ))
    fig2.add_trace(go.Scatter(
        x=views_cumulative['days_published'],
        y=views_cumulative['median_views'],
        mode='lines',
        name='50th Percentile (Median)',
        line=dict(color='black', dash='dash')
    ))
    fig2.add_trace(go.Scatter(
        x=views_cumulative['days_published'],
        y=views_cumulative['80pct_views'],
        mode='lines',
        name='80th Percentile',
        line=dict(color='royalblue', dash='dash')
    ))
    fig2.add_trace(go.Scatter(
        x=first_30['days_published'],
        y=first_30['Views'].cumsum(),
        mode='lines',
        name='Current Video',
        line=dict(color='firebrick', width=8)
    ))
    fig2.update_layout(
        title='View Comparison: First 30 Days',
        xaxis_title='Days Since Published',
        yaxis_title='Cumulative Views'
    )
    st.plotly_chart(fig2, use_container_width=True)
    
