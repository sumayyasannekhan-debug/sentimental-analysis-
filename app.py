from flask import Flask, render_template, request
from reddit_scraper import get_reddit_data
from preprocess import preprocess_df
from sentiment import analyze_df
from wordcloud import WordCloud
import plotly.express as px
import plotly
import json
import base64
import io

app = Flask(__name__)

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    keyword = request.form.get("keyword")
    limit = int(request.form.get("limit", 50))

    # Pipeline
    df = get_reddit_data(keyword, limit)
    df = preprocess_df(df)
    df = analyze_df(df)

    # Sentiment counts
    counts = df["sentiment"].value_counts().reset_index()
    counts.columns = ["Sentiment", "Count"]

    # Pie chart
    pie = px.pie(counts, names="Sentiment", values="Count",
                 color="Sentiment",
                 color_discrete_map={
                     "Positive": "#2ecc71",
                     "Negative": "#e74c3c",
                     "Neutral": "#95a5a6"
                 })
    pie_json = json.dumps(pie, cls=plotly.utils.PlotlyJSONEncoder)

    # Bar chart - sentiment over time
    df["date"] = df["created"].dt.date
    timeline = df.groupby(["date", "sentiment"]).size().reset_index(name="count")
    bar = px.bar(timeline, x="date", y="count", color="sentiment",
                 color_discrete_map={
                     "Positive": "#2ecc71",
                     "Negative": "#e74c3c",
                     "Neutral": "#95a5a6"
                 })
    bar_json = json.dumps(bar, cls=plotly.utils.PlotlyJSONEncoder)

    # Word cloud
    all_text = " ".join(df["cleaned"].dropna())
    wc = WordCloud(width=800, height=400, background_color="white").generate(all_text)
    img = io.BytesIO()
    wc.to_image().save(img, format="PNG")
    img.seek(0)
    wc_base64 = base64.b64encode(img.read()).decode("utf-8")

    # Summary stats
    pos = len(df[df["sentiment"] == "Positive"])
    neg = len(df[df["sentiment"] == "Negative"])
    neu = len(df[df["sentiment"] == "Neutral"])
    total = len(df)

    # Add url and image columns if they don't exist
    if "url" not in df.columns:
        df["url"] = ""
    if "image" not in df.columns:
        df["image"] = ""

    posts = df[["title", "subreddit", "sentiment", "polarity", "url", "image"]].head(10).to_dict("records")

    return render_template("results.html",
        keyword=keyword,
        total=total, pos=pos, neg=neg, neu=neu,
        pie_json=pie_json,
        bar_json=bar_json,
        wc_image=wc_base64,
        posts=posts
    )

if __name__ == "__main__":
    app.run(debug=True)