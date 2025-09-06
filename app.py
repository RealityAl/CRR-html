from flask import Flask, jsonify
from flask_cors import CORS
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

app = Flask(__name__)
CORS(app)  # Enable CORS to allow frontend requests

@app.route('/get_stock_data/<ticker>', methods=['GET'])
def get_stock_data(ticker):
    try:
        # Fetch stock data
        stock = yf.Ticker(ticker)
        hist = stock.history(period="1d")
        
        if hist.empty:
            return jsonify({"error": "No data found for ticker"}), 404

        # Last close price
        last_close = hist['Close'].iloc[-1]

        # Fetch risk-free rate (using 10-year Treasury yield as proxy)
        treasury = yf.Ticker("^TNX")
        treasury_data = treasury.history(period="1d")
        if treasury_data.empty:
            risk_free_rate = 0.05  # Fallback to 5% if data unavailable
        else:
            risk_free_rate = treasury_data['Close'].iloc[-1] / 100  # Convert to decimal

        # Calculate historical volatility
        hist_1y = stock.history(period="1y")
        if len(hist_1y) < 2:
            return jsonify({"error": "Insufficient historical data for volatility"}), 404
        
        # Calculate daily returns
        returns = hist_1y['Close'].pct_change().dropna()
        volatility = np.std(returns) * np.sqrt(252)  # Annualized volatility

        return jsonify({
            "last_close": round(float(last_close), 2),
            "risk_free_rate": round(float(risk_free_rate), 4),
            "volatility": round(float(volatility), 4)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)