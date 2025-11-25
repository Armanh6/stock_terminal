import yfinance as yf
from datetime import datetime

def get_stock_info(ticker: str):
    """Fetch and print current info for a given ticker."""
    ticker = ticker.upper().strip()
    stock = yf.Ticker(ticker)

    try:
        info = stock.info  # dict of info (may be slow the first time)

        current_price = info.get("currentPrice", info.get("regularMarketPrice"))
        if current_price is None:
            print(f"\nCould not find valid quote data for '{ticker}'. "
                  f"It might not be a NASDAQ/NYSE stock or data is unavailable.")
            return

        short_name = info.get("shortName", "N/A")
        long_name = info.get("longName", "N/A")
        currency = info.get("currency", "N/A")
        previous_close = info.get("previousClose", "N/A")
        open_price = info.get("open", "N/A")
        day_low = info.get("dayLow", "N/A")
        day_high = info.get("dayHigh", "N/A")
        exchange = info.get("exchange", "N/A")
        sector = info.get("sector", "N/A")
        industry = info.get("industry", "N/A")
        market_cap = info.get("marketCap", "N/A")

        print("\n" + "=" * 50)
        print(f" Ticker:        {ticker}")
        print(f" Short Name:    {short_name}")
        print(f" Long Name:     {long_name}")
        print(f" Exchange:      {exchange}")
        print(f" Sector:        {sector}")
        print(f" Industry:      {industry}")
        print("-" * 50)
        print(f" Currency:      {currency}")
        print(f" Current Price: {current_price}")
        print(f" Previous Close:{previous_close}")
        print(f" Open:          {open_price}")
        print(f" Day Low:       {day_low}")
        print(f" Day High:      {day_high}")
        print(f" Market Cap:    {market_cap}")
        print("=" * 50)

    except Exception as e:
        print(f"\nError fetching data for {ticker}: {e}")


def show_history(ticker: str, period: str = "30d", interval: str = "1d"):
    """Fetch and print historical OHLCV data for the last period."""
    ticker = ticker.upper().strip()
    stock = yf.Ticker(ticker)

    try:
        hist = stock.history(period=period, interval=interval)

        if hist.empty:
            print(f"\nNo historical data found for '{ticker}' (period={period}, interval={interval}).")
            return

        print(f"\nLast {period} of daily data for {ticker}:")
        print("-" * 80)
        print(f"{'Date':<12} {'Open':>10} {'High':>10} {'Low':>10} {'Close':>10} {'Volume':>12}")
        print("-" * 80)

        # hist index is DatetimeIndex, iterate over rows
        for date, row in hist.iterrows():
            date_str = date.strftime("%Y-%m-%d")
            open_ = row['Open']
            high_ = row['High']
            low_ = row['Low']
            close_ = row['Close']
            volume_ = int(row['Volume'])

            print(f"{date_str:<12} "
                  f"{open_:>10.2f} {high_:>10.2f} {low_:>10.2f} {close_:>10.2f} {volume_:>12,d}")

        print("-" * 80)

    except Exception as e:
        print(f"\nError fetching historical data for {ticker}: {e}")


def save_history_to_csv(ticker: str, period: str = "30d", interval: str = "1d"):
    """Fetch historical data and save it to a CSV file."""
    ticker = ticker.upper().strip()
    stock = yf.Ticker(ticker)

    try:
        hist = stock.history(period=period, interval=interval)

        if hist.empty:
            print(f"\nNo historical data found for '{ticker}'. Nothing saved.")
            return

        # Default filename: e.g. AAPL_30d_daily_2025-11-25.csv
        date_str = datetime.now().strftime("%Y-%m-%d")
        default_filename = f"{ticker}_{period}_{interval}_{date_str}.csv"

        print(f"\nDefault filename: {default_filename}")
        custom_name = input("Enter a custom filename or press Enter to use default: ").strip()
        filename = custom_name if custom_name else default_filename

        hist.to_csv(filename)
        print(f"\nSaved historical data for {ticker} to '{filename}'")

    except Exception as e:
        print(f"\nError saving historical data for {ticker}: {e}")


def print_menu(current_ticker: str | None):
    print("\n" + "=" * 50)
    print("      STOCK TERMINAL")
    print("=" * 50)
    print(f" Current ticker: {current_ticker if current_ticker else 'None selected'}")
    print("-" * 50)
    print(" 1) Change ticker")
    print(" 2) Show current quote")
    print(" 3) Show last 30 days of daily prices")
    print(" 4) Save last 30 days to CSV")
    print(" 5) Quit")
    print("=" * 50)


def main():
    current_ticker = None

    print("Welcome to the Python Stock Terminal (yfinance-powered) 📈")

    while True:
        print_menu(current_ticker)
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            # Change ticker
            new_ticker = input("Enter NASDAQ/NYSE ticker (e.g. AAPL, MSFT, TSLA): ").strip()
            if new_ticker:
                current_ticker = new_ticker.upper()
                print(f"Ticker set to {current_ticker}.")

        elif choice == "2":
            # Show current quote
            if not current_ticker:
                print("\nNo ticker selected. Choose option 1 first.")
            else:
                get_stock_info(current_ticker)

        elif choice == "3":
            # Show last 30 days
            if not current_ticker:
                print("\nNo ticker selected. Choose option 1 first.")
            else:
                show_history(current_ticker, period="30d", interval="1d")

        elif choice == "4":
            # Save last 30 days to CSV
            if not current_ticker:
                print("\nNo ticker selected. Choose option 1 first.")
            else:
                save_history_to_csv(current_ticker, period="30d", interval="1d")

        elif choice == "5":
            print("\nGoodbye! 👋")
            break

        else:
            print("\nInvalid choice. Please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()
