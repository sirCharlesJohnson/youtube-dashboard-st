# 📊 YouTube Channel Performance Dashboard

An interactive analytics dashboard built in Python and Streamlit to evaluate channel-wide KPIs and individual video performance against 12-month median baselines.

🔗 **Live App:** [Launch YouTube Performance Dashboard](https://https://youtube-dashboard-st-y5vk5utbnkkxhtk87kngp7.streamlit.app/)

---

## ✨ Features

* **Aggregate Metrics View**
  * **10 Headline KPI Cards:** Compares 6-month median performance against 12-month baselines across Views, Likes, Subscribers, Shares, Comments, RPM (USD), Average Percentage Viewed, Average Duration, Engagement Ratio, and Views per Subscriber Gained.
  * **Color-Coded Baseline Comparison Table:** Highlights above-baseline video metrics in green and below-baseline metrics in red.
* **Individual Video Analysis View**
  * **Video Selector & 10 Matching KPI Cards:** Evaluates any single video against the channel's 12-month median benchmark.
  * **Audience Breakdown Chart:** Interactive horizontal bar chart displaying views by subscriber status and country (USA, India, Other).
  * **First 30 Days Cumulative Views Chart:** Tracks a video's cumulative view trajectory against the channel's 20th, 50th (median), and 80th percentiles.

---

## 📸 Screenshots

> *Tip: Save screenshots into an `assets/` folder in your repo and update the paths below.*

* **Aggregate Metrics View:** `![Aggregate Metrics](assets/aggregate_view.png)`
* **Individual Video Analysis:** `![Individual Video](assets/individual_video_view.png)`

---

## 🛠️ Tech Stack & Local Setup

* **Frontend & Hosting:** Streamlit & Streamlit Community Cloud
* **Data & Visualization:** Python, Pandas, NumPy, Plotly

To run locally:
```bash
git clone https://https://github.com
cd youtube-dashboard-st
pip install -r requirements.txt
streamlit run Charles_Dashboard.py
```
