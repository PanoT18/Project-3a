from flask import Flask, render_template, request
import pygal
from request import makeRequest
import csv
from datetime import datetime

app = Flask(__name__)

# Load stock symbols from CSV
def load_stocks():
    stocks = []
    with open("stocks.csv", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            stocks.append(row["Symbol"])
    print(f"Successfully loaded {len(stocks)} stocks from CSV")
    return stocks

@app.route("/", methods=["GET", "POST"])
def index():
    stocks = load_stocks()
    chart_data = None
    error_message = None

    # Only process if form was submitted
    if request.method == "POST":
        symbol = request.form.get("symbol")
        chart_type = request.form.get("chart_type")
        time_choice = request.form.get("time_choice")
        start_date = request.form.get("start_date")
        end_date = request.form.get("end_date")

        # Validate date inputs
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
            if end < start:
                error_message = "End date must be after start date."
        except Exception:
            error_message = "Invalid date format. Use YYYY-MM-DD."

        if not error_message:
            intervals = ["TIME_SERIES_INTRADAY", "TIME_SERIES_DAILY", "TIME_SERIES_WEEKLY", "TIME_SERIES_MONTHLY"]
            try:
                stock_data = makeRequest(intervals[int(time_choice)-1], symbol, "KST2CQHMXDNNVQAX", start_date, end_date)
                
                if not stock_data:
                    error_message = "No data found. Check your API key or date range."
                else:
                    key = list(stock_data.keys())[1]
                    dates = sorted(stock_data[key].keys())

                    open_values = [float(stock_data[key][d]["1. open"]) for d in dates]
                    high_values = [float(stock_data[key][d]["2. high"]) for d in dates]
                    low_values = [float(stock_data[key][d]["3. low"]) for d in dates]
                    close_values = [float(stock_data[key][d]["4. close"]) for d in dates]

                    chart = pygal.Bar() if chart_type == "bar" else pygal.Line()
                    chart.title = f"{symbol} Stock Chart"
                    chart.x_labels = dates
                    chart.add("Open", open_values)
                    chart.add("High", high_values)
                    chart.add("Low", low_values)
                    chart.add("Close", close_values)

                    chart_data = chart.render_data_uri()
            except Exception as e:
                error_message = f"Error: {e}"

    return render_template("index.html", stocks=stocks, chart=chart_data, error=error_message)


if __name__ == "__main__":
    app.run(host='0.0.0.0')