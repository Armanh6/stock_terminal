import yfinance as yf
from datetime import datetime
from typing import Optional

from colorama import init, Fore, Style

# Initialize colorama for colored terminal output
init(autoreset=True)


# =========================
# Data fetching functions
# =========================

def fetch_stock_info(ticker: str) -> Optional[dict]:
    """Fetch basic stock info as a dict. Return None if invalid."""
    ticker = ticker.upper().strip()
    stock = yf.Ticker(ticker)

    try:
        info = stock.info  # may be slow on first use
    except Exception as e:
        print(f"{Fore.RED}Error fetching info for {ticker}: {e}{Style.RESET_ALL}")
        return None

    current_price = info.get("currentPrice", info.get("regularMarketPrice"))
    if current_price is None:
        return None

    previous_close = info.get("previousClose")

    return {
        "ticker": ticker,
        "short_name": info.get("shortName", "N/A"),
        "long_name": info.get("longName", "N/A"),
        "exchange": info.get("exchange", "N/A"),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "currency": info.get("currency", "N/A"),
        "current_price": current_price,
        "previous_close": previous_close,
        "open": info.get("open", "N/A"),
        "day_low": info.get("dayLow", "N/A"),
        "day_high": info.get("dayHigh", "N/A"),
        "market_cap": info.get("marketCap", "N/A"),
    }


def fetch_history(ticker: str, period: str = "30d", interval: str = "1d"):
    """Fetch historical OHLCV data as a pandas DataFrame."""
    ticker = ticker.upper().strip()
    stock = yf.Ticker(ticker)

    try:
        hist = stock.history(period=period, interval=interval)
        return hist
    except Exception as e:
        print(f"{Fore.RED}Error fetching historical data for {ticker}: {e}{Style.RESET_ALL}")
        return None


# =========================
# Printing / formatting
# =========================

def print_stock_info(data: dict) -> None:
    """Pretty-print stock info with colors."""
    ticker = data["ticker"]
    current_price = data["current_price"]
    previous_close = data["previous_close"]

    change_str = "N/A"
    change_color = Style.RESET_ALL
    if previous_close not in (None, "N/A"):
        try:
            change = current_price - previous_close
            change_pct = (change / previous_close) * 100
            change_color = Fore.GREEN if change >= 0 else Fore.RED
            sign = "+" if change >= 0 else ""
            change_str = f"{sign}{change:.2f} ({sign}{change_pct:.2f}%)"
        except Exception:
            pass

    print("\n" + "=" * 60)
    print(Fore.CYAN + f"  {ticker}  -  {data['short_name']}" + Style.RESET_ALL)
    print("=" * 60)
    print(f" Long Name:      {data['long_name']}")
    print(f" Exchange:       {data['exchange']}")
    print(f" Sector:         {data['sector']}")
    print(f" Industry:       {data['industry']}")
    print("-" * 60)
    print(f" Currency:       {data['currency']}")
    print(f" Current Price:  {Fore.YELLOW}{current_price}{Style.RESET_ALL}")
    print(f" Previous Close: {previous_close}")
    print(f" Open:           {data['open']}")
    print(f" Day Low:        {data['day_low']}")
    print(f" Day High:       {data['day_high']}")
    print(f" Market Cap:     {data['market_cap']}")
    print(f" Change:         {change_color}{change_str}{Style.RESET_ALL}")
    print("=" * 60)


def print_history(ticker: str, hist, period: str, interval: str) -> None:
    """Pretty-print historical OHLCV data."""
    if hist is None or hist.empty:
        print(f"{Fore.RED}No historical data for {ticker} (period={period}, interval={interval}).{Style.RESET_ALL}")
        return

    print(f"\n{Fore.CYAN}Historical data for {ticker} (period={period}, interval={interval}){Style.RESET_ALL}")
    print("-" * 80)
    print(f"{'Date':<12} {'Open':>10} {'High':>10} {'Low':>10} {'Close':>10} {'Volume':>12}")
    print("-" * 80)

    for date, row in hist.iterrows():
        date_str = date.strftime("%Y-%m-%d")
        open_ = row["Open"]
        high_ = row["High"]
        low_ = row["Low"]
        close_ = row["Close"]
        volume_ = int(row["Volume"])

        print(f"{date_str:<12} "
              f"{open_:>10.2f} {high_:>10.2f} {low_:>10.2f} {close_:>10.2f} {volume_:>12,d}")

    print("-" * 80)


# =========================
# Utility helpers
# =========================

def ask_history_params():
    """Ask user for period & interval, with defaults."""
    print("\nChoose period (examples: 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max)")
    period = input("Period [30d]: ").strip() or "30d"

    print("Choose interval (examples: 1d, 1h, 30m, 15m, 5m, 1m)")
    interval = input("Interval [1d]: ").strip() or "1d"

    return period, interval


def save_history_to_csv(ticker: str, hist, period: str, interval: str) -> None:
    """Save history DataFrame to CSV."""
    if hist is None or hist.empty:
        print(f"{Fore.RED}No data to save for {ticker}.{Style.RESET_ALL}")
        return

    date_str = datetime.now().strftime("%Y-%m-%d")
    default_filename = f"{ticker}_{period}_{interval}_{date_str}.csv"

    print(f"\nDefault filename: {default_filename}")
    name_input = input("Enter custom filename or press Enter to use default: ").strip()
    filename = name_input if name_input else default_filename

    try:
        hist.to_csv(filename)
        print(f"{Fore.GREEN}Saved historical data for {ticker} to '{filename}'.{Style.RESET_ALL}")
    except Exception as e:
        print(f"{Fore.RED}Error saving CSV: {e}{Style.RESET_ALL}")


def compare_two_tickers(t1: str, t2: str) -> None:
    """Compare current price and % change for two tickers."""
    t1 = t1.upper().strip()
    t2 = t2.upper().strip()

    d1 = fetch_stock_info(t1)
    d2 = fetch_stock_info(t2)

    if d1 is None:
        print(f"{Fore.RED}No data for {t1}.{Style.RESET_ALL}")
        return
    if d2 is None:
        print(f"{Fore.RED}No data for {t2}.{Style.RESET_ALL}")
        return

    def compute_change(data):
        price = data["current_price"]
        prev = data["previous_close"]
        if prev in (None, "N/A"):
            return None
        return (price - prev) / prev * 100

    c1 = compute_change(d1)
    c2 = compute_change(d2)

    print("\n" + Fore.CYAN + "Comparison" + Style.RESET_ALL)
    print("-" * 50)
    print(f"{'Ticker':<10} {'Price':>10} {'Change %':>12}")
    print("-" * 50)

    def row(data, change):
        price = data["current_price"]
        if change is None:
            change_str = "N/A"
            color = Style.RESET_ALL
        else:
            sign = "+" if change >= 0 else ""
            color = Fore.GREEN if change >= 0 else Fore.RED
            change_str = f"{sign}{change:.2f}"
        print(f"{data['ticker']:<10} {price:>10.2f} {color}{change_str:>12}{Style.RESET_ALL}")

    row(d1, c1)
    row(d2, c2)
    print("-" * 50)


# =========================
# Menu / main loop
# =========================

def print_menu(current_ticker: Optional[str]) -> None:
    print("\n" + "=" * 60)
    print(Fore.CYAN + "          PYTHON STOCK TERMINAL" + Style.RESET_ALL)
    print("=" * 60)
    print(" Current ticker: "
          + (Fore.YELLOW + current_ticker + Style.RESET_ALL if current_ticker else Fore.RED + "None" + Style.RESET_ALL))
    print("-" * 60)
    print(" 1) Change ticker")
    print(" 2) Show current quote")
    print(" 3) Show historical prices (custom)")
    print(" 4) Save historical prices to CSV")
    print(" 5) Compare two tickers")
    print(" 6) Quit")
    print("=" * 60)


def main():
    current_ticker: Optional[str] = None
    print("Welcome to the Python Stock Terminal (yfinance-powered) 📈")

    while True:
        print_menu(current_ticker)
        choice = input("Choose an option (1-6): ").strip()

        if choice == "1":
            # Change ticker
            new_ticker = input("Enter ticker (e.g. AAPL, MSFT, TSLA): ").strip()
            if new_ticker:
                current_ticker = new_ticker.upper()
                print(f"{Fore.GREEN}Ticker set to {current_ticker}.{Style.RESET_ALL}")

        elif choice == "2":
            # Show current quote
            if not current_ticker:
                print(f"{Fore.RED}No ticker selected. Choose option 1 first.{Style.RESET_ALL}")
                continue
            data = fetch_stock_info(current_ticker)
            if data is None:
                print(f"{Fore.RED}Could not fetch data for {current_ticker}.{Style.RESET_ALL}")
            else:
                print_stock_info(data)

        elif choice == "3":
            # Show historical (custom)
            if not current_ticker:
                print(f"{Fore.RED}No ticker selected. Choose option 1 first.{Style.RESET_ALL}")
                continue
            period, interval = ask_history_params()
            hist = fetch_history(current_ticker, period=period, interval=interval)
            print_history(current_ticker, hist, period, interval)

        elif choice == "4":
            # Save historical (custom)
            if not current_ticker:
                print(f"{Fore.RED}No ticker selected. Choose option 1 first.{Style.RESET_ALL}")
                continue
            period, interval = ask_history_params()
            hist = fetch_history(current_ticker, period=period, interval=interval)
            save_history_to_csv(current_ticker, hist, period, interval)

        elif choice == "5":
            # Compare two tickers
            t1 = input("First ticker: ").strip()
            t2 = input("Second ticker: ").strip()
            if not t1 or not t2:
                print(f"{Fore.RED}You must enter two tickers.{Style.RESET_ALL}")
            else:
                compare_two_tickers(t1, t2)

        elif choice == "6":
            print("\nGoodbye! 👋")
            break

        else:
            print(f"{Fore.RED}Invalid choice. Please enter a number between 1 and 6.{Style.RESET_ALL}")


if __name__ == "__main__":
    main()
