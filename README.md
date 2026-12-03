# Quantum Stock Profit Hunter V41 — Prosperity for Everyone

**Free, educational stock-market research and practice software.** This public release contains the complete V41 program source code, rather than a trading service or real-money investment recommendation.

## What it does

- Runs on Windows with **Python 3.10 or newer** using the supplied `START.bat`.
- Lets beginners experiment with a simulated $5 starting balance (or change the practice budget).
- Explores small-account stock strategies using **artificial markets** and optionally real historical price data from Alpaca paper-market data.
- Rejects unqualified simulated strategies and can decide to keep practice money in cash.
- Displays hypothetical dollar profits, losses, trading expenses, and simple summaries.
- Offers a hypothetical humanitarian donation calculator and free market-research information.
- Includes source code and tests for transparency.

## Get started (Windows)

1. Select **Code → Download ZIP** on this GitHub repository, or clone it.
2. Extract all files into a folder. Do not open programs directly inside the ZIP.
3. Install Python 3.10+ from [python.org](https://www.python.org/downloads/) if it is not already installed. When installing on Windows, select **Add Python to PATH**.
4. Open the extracted folder, then double-click **START.bat**.
5. Your default browser should open a **local** page. If not, read the command window for the localhost address and open it.
6. Use the **FREE $5 PRACTICE** button. No brokerage account or API key is needed for artificial-market practice.
7. Review the dollar summary. **No real money is invested** through this practice button.

### Optional historical market practice

Alpaca historical research requires an account and paper-trading API credentials, entered locally. Never post or share API keys. The program's connection to Alpaca or any outside site needs Internet access; its availability has not been independently guaranteed.

## Important safety information

This is experimental financial software intended for education. **No strategy has been proven profitable in future real markets.** Simulated results are not actual earnings and can differ drastically from real trading because of slippage, spreads, liquidity, taxes, market conditions, delayed data, and other factors. In V41's default experiment, no configuration qualified consistently across all four artificial market types.

**Automated real-money orders are disabled.** The application includes optional read-only real account awareness and restricted manual *paper* account functionality. Never use money needed for rent, food, medicine, or utilities to test unproven investment strategies.

There is no required paid subscription or required commercial AI service for the simulation. Your Internet service provider, optional third-party products, or broker may have separate fees or limits.

This program runs a local HTTP server and opens a page on your computer. **Do not publicly deploy it or expose it to the Internet without a separate security review**; public servers are not supported by this release. Avoid entering brokerage keys on any computer you do not trust.

## Verification and limitations

- Targeted V41 tests were reported as 21 passed in the supplied project report, but they do not cover every previous subsystem.
- An additional regression command run before this public release executed **41 tests: 37 passed, 3 errors, 1 failure**. The four exceptions are older tests that expect V34–V39 strategy endpoints intentionally disabled by V41.
- Automated tests have not established live-broker integration, platform-wide compatibility, safety for public cloud hosting, or actual profitable trading.
- This package was scanned for likely embedded credentials and personal email addresses. No actual brokerage key or email address was detected. Security scans cannot guarantee the absence of every vulnerability.

## Running targeted tests

In the extracted folder, open Command Prompt and run:

```sh
python -m unittest -q test_v41 test_micro test_awareness
```

## Free redistribution

The author has authorized free downloads and free sharing. See `SHARING_NOTICE.txt` for the precise terms of this release. There is no charge for this educational package.

**Mission:** make financial education understandable and accessible, not promise impossible profits or encourage speculation with essential household money.