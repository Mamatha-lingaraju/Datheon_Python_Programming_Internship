import csv
import os

SUMMARY_FILE = "portfolio_summary.csv"
COMPANY_FILE = "sp500_companies.csv"  # the S&P 500 dataset, renamed to this

# Used when live prices are unavailable
FALLBACK_PRICES = {
    "AAPL": 230.50,
    "MSFT": 415.20,
    "GOOGL": 175.80,
    "AMZN": 205.10,
    "TSLA": 310.40,
}


def load_companies():
    """Read the S&P 500 list into {symbol: {"name": ..., "sector": ...}}."""
    companies = {}
    if not os.path.exists(COMPANY_FILE):
        print(f"Note: {COMPANY_FILE} not found. Ticker names will not be shown.\n")
        return companies

    with open(COMPANY_FILE, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            symbol = (row.get("Symbol") or "").strip().upper()
            if symbol:
                companies[symbol] = {
                    "name": (row.get("Security") or "").strip(),
                    "sector": (row.get("GICS Sector") or "").strip(),
                }
    return companies


def get_live_price(ticker):
    """Try a live price with yfinance (if installed). Returns None on failure."""
    try:
        import yfinance as yf
        price = yf.Ticker(ticker).fast_info["last_price"]
        return float(price) if price else None
    except Exception:
        return None


def get_current_price(ticker):
    """Live price first, then sample price, then ask the user to type one."""
    price = get_live_price(ticker)
    if price:
        return price
    if ticker in FALLBACK_PRICES:
        return FALLBACK_PRICES[ticker]

    while True:
        raw = input(f"No price found for {ticker}. Enter its current price "
                    f"(or press Enter to skip): ").strip()
        if not raw:
            return None
        try:
            value = float(raw)
            if value > 0:
                return value
        except ValueError:
            pass
        print("Please enter a positive number.")


def get_positions(companies):
    """Ask the user for holdings until they enter a blank ticker."""
    positions = {}
    print("Enter your holdings. Leave the ticker blank to finish.\n")

    while True:
        ticker = input("Ticker symbol: ").strip().upper()
        if not ticker:
            break

        if companies and ticker not in companies:
            print(f"{ticker} is not in the S&P 500 list. Check the spelling.\n")
            continue

        try:
            buy_price = float(input("Buy price per share: "))
            shares = float(input("Number of shares: "))
        except ValueError:
            print("Please enter numbers for price and shares.\n")
            continue

        if buy_price <= 0 or shares <= 0:
            print("Price and shares must be greater than zero.\n")
            continue

        if ticker in positions:
            print(f"{ticker} was already entered. Replacing it.")
        positions[ticker] = {"buy_price": buy_price, "shares": shares}

        name = companies.get(ticker, {}).get("name", "")
        label = f" ({name})" if name else ""
        print(f"Added {shares:g} share(s) of {ticker}{label}.\n")

    return positions


def build_report(positions, companies):
    """Calculate invested capital, current value and gain/loss for each holding."""
    rows = []
    print("\nLooking up current prices...")
    for ticker, pos in positions.items():
        current_price = get_current_price(ticker)
        if current_price is None:
            print(f"Skipping {ticker} (no price).")
            continue

        invested = pos["buy_price"] * pos["shares"]
        current_value = current_price * pos["shares"]
        gain = current_value - invested
        gain_pct = (gain / invested) * 100

        rows.append({
            "ticker": ticker,
            "name": companies.get(ticker, {}).get("name", ""),
            "buy_price": pos["buy_price"],
            "current_price": current_price,
            "shares": pos["shares"],
            "invested": invested,
            "current_value": current_value,
            "gain": gain,
            "gain_pct": gain_pct,
        })
    return rows


def print_report(rows):
    """Print a formatted table and return the portfolio totals."""
    header = (f"{'Ticker':<8}{'Buy':>10}{'Current':>10}{'Shares':>10}"
              f"{'Invested':>12}{'Value':>12}{'Gain/Loss':>12}{'Gain %':>9}")
    print("\n" + header)
    print("-" * len(header))

    for r in rows:
        print(f"{r['ticker']:<8}{r['buy_price']:>10.2f}{r['current_price']:>10.2f}"
              f"{r['shares']:>10g}{r['invested']:>12.2f}{r['current_value']:>12.2f}"
              f"{r['gain']:>+12.2f}{r['gain_pct']:>+8.2f}%")

    total_invested = sum(r["invested"] for r in rows)
    total_value = sum(r["current_value"] for r in rows)
    total_gain = total_value - total_invested
    total_pct = (total_gain / total_invested * 100) if total_invested else 0

    print("-" * len(header))
    print(f"{'TOTAL':<8}{'':>10}{'':>10}{'':>10}{total_invested:>12.2f}"
          f"{total_value:>12.2f}{total_gain:>+12.2f}{total_pct:>+8.2f}%")
    return total_invested, total_value, total_gain, total_pct


def write_summary(rows, totals):
    """Save the holdings and totals to portfolio_summary.csv."""
    total_invested, total_value, total_gain, total_pct = totals
    with open(SUMMARY_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Ticker", "Company", "Buy Price", "Current Price", "Shares",
                         "Invested", "Current Value", "Gain/Loss", "Gain/Loss %"])
        for r in rows:
            writer.writerow([r["ticker"], r["name"], f"{r['buy_price']:.2f}",
                             f"{r['current_price']:.2f}", f"{r['shares']:g}",
                             f"{r['invested']:.2f}", f"{r['current_value']:.2f}",
                             f"{r['gain']:.2f}", f"{r['gain_pct']:.2f}"])
        writer.writerow(["TOTAL", "", "", "", "",
                         f"{total_invested:.2f}", f"{total_value:.2f}",
                         f"{total_gain:.2f}", f"{total_pct:.2f}"])
    print(f"\nSummary saved to {SUMMARY_FILE}")


def main():
    print("=" * 40)
    print("     STOCK PORTFOLIO TRACKER")
    print("=" * 40)

    companies = load_companies()
    positions = get_positions(companies)
    if not positions:
        print("No holdings entered. Exiting.")
        return

    rows = build_report(positions, companies)
    if not rows:
        print("None of your tickers had a price. Nothing to report.")
        return

    totals = print_report(rows)
    write_summary(rows, totals)


if __name__ == "__main__":
    main()
