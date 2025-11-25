import yfinance as yf

def get_stock_info(ticker: str):
    ticker = ticker.upper().strip()
    stock = yf.Ticker(ticker)

    try:
        info = stock.info  # yfinance fetches a big dict of info

        # Some fields might be missing, so use .get() with defaults
        short_name = info.get("shortName", "N/A")
        long_name = info.get("longName", "N/A")
        currency = info.get("currency", "N/A")
        current_price = info.get("currentPrice", info.get("regularMarketPrice", "N/A"))
        previous_close = info.get("previousClose", "N/A")
        open_price = info.get("open", "N/A")
        day_low = info.get("dayLow", "N/A")
        day_high = info.get("dayHigh", "N/A")
        exchange = info.get("exchange", "N/A")
        sector = info.get("sector", "N/A")
        industry = info.get("industry", "N/A")
        market_cap = info.get("marketCap", "N/A")

        print(f"\n=== {ticker} ===")
        print(f"Short Name:     {short_name}")
        print(f"Long Name:      {long_name}")
        print(f"Exchange:       {exchange}")
        print(f"Sector:         {sector}")
        print(f"Industry:       {industry}")
        print(f"Currency:       {currency}")
        print(f"Current Price:  {current_price}")
        print(f"Previous Close: {previous_close}")
        print(f"Open:           {open_price}")
        print(f"Day Low:        {day_low}")
        print(f"Day High:       {day_high}")
        print(f"Market Cap:     {market_cap}")

    except Exception as e:
        print(f"Error fetching data for {ticker}: {e}")

def main():
    while True:
        user_input = input("\nEnter a NASDAQ/NYSE ticker (or 'q' to quit): ").strip()
        if user_input.lower() in ["q", "quit", "exit"]:
            break
        if not user_input:
            continue

        get_stock_info(user_input)

if __name__ == "__main__":
    main()
