from textblob import TextBlob

def get_sentiment(text):
    analysis = TextBlob(str(text))
    polarity = analysis.sentiment.polarity

    if polarity > 0.1:
        return "Positive"
    elif polarity < -0.1:
        return "Negative"
    else:
        return "Neutral"

def analyze_df(df):
    df["sentiment"] = df["clean_text"].apply(get_sentiment)
    df["polarity"] = df["clean_text"].apply(
        lambda x: TextBlob(str(x)).sentiment.polarity
    )
    return df