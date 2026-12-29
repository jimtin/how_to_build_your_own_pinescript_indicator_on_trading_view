# Episode 1 · Your first TradingView indicator

[Read the article on Medium](https://appnologyjames.medium.com/build-your-first-tradingview-indicator-pinescript-for-beginners-b40137a908db) · [Open the complete Pine Script](./my-first-sma-indicator.pine)

## Add the indicator to your chart

1. Open a chart in TradingView and create a new indicator in the **Pine Editor**.
2. Replace the starter code with the [complete script](./my-first-sma-indicator.pine).
3. Save the script and select **Add to chart**.

Look for **My First SMA Indicator** on the chart. The orange line averages the last 9 closing prices. The blue line averages the last 25.

## Try changing one length

Open the indicator’s **Settings → Inputs** and change **SMA 1 (Orange)** from 9 to 5. Leave **SMA 2 (Blue)** at 25. The orange line now reacts more quickly to price changes. Find a spot where it crosses the blue line. That’s the event you’ll mark in Episode 2.

Each length accepts a whole number from 1 to 500. A length of 9 means nine one-minute candles on a one-minute chart or nine daily candles on a daily chart.

## Code snippets in article order

1. [Declare the Pine version and indicator](https://gist.github.com/jimtin/836eb317e4a8dfd79f45f9d872f50280)
2. [Define the two adjustable lengths](https://gist.github.com/jimtin/47c6bc199361b9e38b71112b6ebf8309)
3. [Calculate both moving averages](https://gist.github.com/jimtin/0139a55ea5aa227701207b8fbcfff831)
4. [Plot the orange and blue lines](https://gist.github.com/jimtin/8524f984edf82f4e25ac0782f873c770)

[All episodes](../README.md) · [Next: Mark the crossover](../Ep2%3ACrossover_Arrows/)
