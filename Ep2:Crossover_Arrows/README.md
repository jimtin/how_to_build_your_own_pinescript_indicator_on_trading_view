# Episode 2 · SMA crossover arrows

[Read the article on Medium](https://appnologyjames.medium.com/make-your-tradingview-chart-more-useful-visuals-with-pine-script-226b5da3b0c1) · [Open the complete Pine Script](./sma-crossover-arrows.pine)

Replace the Episode 1 code in the Pine Editor with the [crossover script](./sma-crossover-arrows.pine). Save it and update the indicator on your chart. This version includes both moving averages.

## Read the arrows

- **Green arrow below the candle** means SMA 1 (orange) crossed above SMA 2 (blue).
- **Red arrow above the candle** means SMA 1 crossed below SMA 2.

The script waits for the candle to close. If the lines cross and then move back before the close, you won’t see an arrow.

## Adjust the spacing

Open **Settings → Inputs**. Turn **Show Crossovers** off to hide the arrows and keep both lines. Change **Arrow Spacing** to move the arrows closer to or farther from the candles.

The default gap is half the 14-bar Average True Range (ATR). For a green arrow, the script starts at the lowest of the candle’s low and both SMAs, then subtracts the gap. For a red arrow, it adds the gap to the highest of the candle’s high and both SMAs. Try changing the spacing from 0.5 to 0.2 to bring the arrows closer.

## Code snippets in article order

1. [Detect a crossover at candle close](https://gist.github.com/jimtin/5b8fc288662055d25da59b7217365100)
2. [Calculate the arrow positions with ATR](https://gist.github.com/jimtin/5ac906e66a01b8ca410dcb4a3c652628)
3. [Draw the arrows with `plotchar()`](https://gist.github.com/jimtin/8aac32048902cf514ccaa9dd06e9def0)

## Pine Script reference

- [`ta.crossover()`](https://www.tradingview.com/pine-script-reference/v6/#fun_ta.crossover) and [`ta.crossunder()`](https://www.tradingview.com/pine-script-reference/v6/#fun_ta.crossunder) detect the direction of the cross.
- [Bar states](https://www.tradingview.com/pine-script-docs/concepts/bar-states/) and [repainting](https://www.tradingview.com/pine-script-docs/concepts/repainting/) explain why the script waits for the close.
- [`ta.atr()`](https://www.tradingview.com/pine-script-reference/v6/#fun_ta.atr) calculates the Average True Range.
- See [Text and shapes](https://www.tradingview.com/pine-script-docs/visuals/text-and-shapes/) for examples of [`plotchar()`](https://www.tradingview.com/pine-script-reference/v6/#fun_plotchar).
- [`input.float()`](https://www.tradingview.com/pine-script-reference/v6/#fun_input.float) and [`input.bool()`](https://www.tradingview.com/pine-script-reference/v6/#fun_input.bool) add the spacing control and the visibility switch.

[All episodes](../README.md) · [Next: Get a crossover alert](../Ep3%3ASMA_Alerts/)
