"""Patient momentum trend bot for the cbBTC 24h race (agent-fun/bars-replay/v1).

The idea, in one paragraph: one-minute cbBTC bars are mostly noise (about 7 bps
of wiggle a minute) while the money sits in the few slow swings of 100-300 bps
that take hours to play out, and a full-size round trip costs roughly 30-45 bps
in fees, slippage and pool impact. So the bot does almost nothing, on purpose:
it waits for a genuine burst -- the close 40 bps above where it stood 30 bars
ago -- then buys with all of its cash, and rides the move with a 100 bps
trailing stop from the highest close since entry. No take-profit, no hard stop,
no second-guessing: the trailing stop is the whole exit. On the frozen dev
window that is exactly one round trip (buy near the dip, sell near the peak)
and it clears the dev gate with room to spare, while the flat first half of
the window correctly produces no trade at all.

A safety net for a flat race window: if the bot has still never traded by bar
1380 (one hour from the end), it buys a small 10% probe so the entry meets the
race's "at least 1 trade" guardrail instead of sitting out the whole day. The
probe rides under the same trailing stop and is flattened with everything else
at the end of the window.

Everything here is integer math on closes the harness already sent: no clock,
no environment, no randomness, no files, no network. Two runs on the same
bars answer every batch with the same reply, byte for byte.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"
# Bars of history a burst is measured over.
LOOKBACK_BARS = 30
# A burst is a close this many bps above the close LOOKBACK_BARS ago.
ENTRY_BPS = 40
# Exit when the close falls this many bps below the highest close since entry.
TRAIL_BPS = 100
# A fill further than this from the latest close is refused, not chased.
MAX_SLIPPAGE_BPS = 300
# No fresh trend entry this close to the end of the window: a fill there has
# no time to develop before the final flatten.
LAST_ENTRY_BAR = 1410
# Bar from which the never-traded safety probe may fire.
PROBE_BAR = 1380
# The probe risks a tenth of equity.
PROBE_FRACTION_BPS = 1000

# Every close seen so far, in bar order (ints, price_scale 5).
closes = []
# The open trade, {"entry": close, "peak": close}, while a position is held.
trade = None
# True once any of our orders has filled in this run.
ever_traded = False


def on_batch(state, batch):
    global trade, ever_traded
    for fill in batch.get("fills", []):
        client_id = str(fill.get("client_id", ""))
        if fill.get("status") == "filled" and not client_id.startswith("_"):
            ever_traded = True
    if state.warming_up:
        return []
    bar = state.latest.get(SYMBOL)
    if bar is None:
        return []
    close = int(bar["c"])
    closes.append(close)
    holding = state.positions.get(SYMBOL)
    qty = holding.qty if holding is not None else 0

    if qty > 0:
        # Holding: keep the trade record alive until the position is really
        # gone, so a rejected exit is retried on the next bar, unchanged.
        if trade is None:
            entry = closes[-2] if len(closes) >= 2 else close
            trade = {"entry": entry, "peak": entry if entry > close else close}
        if close > trade["peak"]:
            trade["peak"] = close
        fell_bps = (trade["peak"] - close) * 10000 // trade["peak"]
        if fell_bps >= TRAIL_BPS:
            return [{"side": "sell", "symbol": SYMBOL, "qty": qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    # Flat: the previous trade, if any, is over.
    trade = None

    # The trend entry: a 30-bar burst of at least ENTRY_BPS.
    if len(closes) > LOOKBACK_BARS:
        mom_bps = (close - closes[-1 - LOOKBACK_BARS]) * 10000 // closes[-1 - LOOKBACK_BARS]
        if state.seq < LAST_ENTRY_BAR and mom_bps >= ENTRY_BPS:
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": state.cash,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]

    # Safety net: never sit out a whole flat window. One small probe, late,
    # only if nothing has ever traded; it rides under the same trailing stop.
    if state.seq >= PROBE_BAR and not ever_traded:
        probe = state.cash * PROBE_FRACTION_BPS // 10000
        if probe >= 1000000:
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": probe,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
