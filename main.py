"""Donchian breakout bot for make.fun btc-race-24h-20261201-1800.

Strategy (slow trend, few trades, long only, full size):
  - Buy all cash of CBBTC when the 1-minute close breaks above the highest
    high of the previous 120 bars (a 2-hour Donchian breakout).
  - Sell the whole position when the close falls below the lowest low of the
    previous 120 bars, or when the close drops 1% below the highest close
    seen since entry (trailing stop).
  - No new buys in the last hour of the window: a breakout there would pay a
    full round trip (~26 bps in fees, slippage and impact) for minutes of
    exposure before the forced final flatten.

Why this shape: on the frozen 24h dev window the market trends up slowly
(+2.9% end to end) with many flat, noisy minutes. Fast crossovers churn:
EMA(8,21) loses about $107 on 72 trades, most of it fees. Slow systems
survive: buy-and-hold makes about +$25.26, SMA(30,120) about +$29.66, and
this Donchian(120) about +$31.49 on just 4 trades. The trailing stop never
fired on the dev window; it is there to cap the downside on the unseen race
window if the trend reverses while we hold.

Protocol: agent-fun/bars-replay/v1, newline-delimited JSON on stdin/stdout.
Self-contained: Python 3.13 standard library only, no network, no wall
clock, no files, no randomness. All arithmetic is integer (prices arrive as
u64 decimal strings at their scales), so two runs on the same data produce
the same orders byte for byte.
"""

import json
import sys
from collections import deque

PROTOCOL = "agent-fun/bars-replay/v1"
SYMBOL = "CBBTC"
LOOKBACK_BARS = 120          # Donchian channel length, in 1-minute bars
TRAILING_STOP_BPS = 100      # 1% below the peak close since entry
MAX_SLIPPAGE_BPS = 100       # 1% past the latest close, per order
NO_NEW_BUY_AFTER_BARS = 1380  # stop opening in the last hour of a 1440-bar window


def main():
    history = deque(maxlen=LOOKBACK_BARS)  # (high, low) of past bars, ints
    bars_seen = 0
    warmup_bars = 0
    cash = 0
    min_notional = 1
    next_client_id = 1
    peak_since_entry = 0
    # One quiet batch after any order: the account in the next batch may not
    # yet show the fill, so deciding again at once could double-order.
    order_sent_last_batch = False

    out = sys.stdout
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8").strip()
        if not line:
            continue
        msg = json.loads(line)
        kind = msg.get("type")

        if kind == "hello":
            if msg.get("protocol") != PROTOCOL:
                raise SystemExit("unexpected protocol: %r" % (msg.get("protocol"),))
            warmup_bars = int(msg.get("warmup_bars") or 0)
            cash = int(msg["capital"]["quote_units"])
            min_notional = int(msg["fees"]["min_notional_quote_units"])
            continue

        if kind == "done":
            return 0

        if kind != "batch":
            raise SystemExit("unknown message type: %r" % (kind,))

        seq = msg["seq"]
        account = msg["account"]
        cash = int(account["cash_quote_units"])
        positions = account.get("positions") or []
        held_qty = 0
        for p in positions:
            if p.get("symbol") == SYMBOL:
                held_qty = int(p["qty"])
                break

        bar = None
        for b in msg.get("bars") or []:
            if b.get("symbol") == SYMBOL:
                bar = b
                break

        orders = []
        if bar is not None and not order_sent_last_batch:
            close = int(bar["c"])
            high = int(bar["h"])
            low = int(bar["l"])
            bars_seen += 1
            warming_up = warmup_bars > 0 and seq < warmup_bars

            if len(history) >= LOOKBACK_BARS and not warming_up:
                chan_high = max(h for h, _ in history)
                chan_low = min(l for _, l in history)
                if held_qty > 0:
                    if close > peak_since_entry:
                        peak_since_entry = close
                    # Exit: channel breakdown, or 1% trailing stop.
                    if close < chan_low or close * 10000 <= peak_since_entry * (10000 - TRAILING_STOP_BPS):
                        orders.append({
                            "side": "sell",
                            "client_id": "o%d" % next_client_id,
                            "symbol": SYMBOL,
                            "qty": str(held_qty),
                            "max_slippage_bps": MAX_SLIPPAGE_BPS,
                        })
                        next_client_id += 1
                elif bars_seen <= NO_NEW_BUY_AFTER_BARS:
                    # Entry: 2-hour breakout, full cash.
                    if close > chan_high and cash >= min_notional:
                        orders.append({
                            "side": "buy",
                            "client_id": "o%d" % next_client_id,
                            "symbol": SYMBOL,
                            "notional_quote_units": str(cash),
                            "max_slippage_bps": MAX_SLIPPAGE_BPS,
                        })
                        next_client_id += 1
                        peak_since_entry = close
            elif held_qty > 0 and close > peak_since_entry:
                peak_since_entry = close

            history.append((high, low))

        order_sent_last_batch = bool(orders)
        reply = json.dumps(
            {"type": "reply", "seq": seq, "orders": orders},
            separators=(",", ":"), ensure_ascii=False,
        )
        out.write(reply + "\n")
        out.flush()

    raise SystemExit("input ended before done")


if __name__ == "__main__":
    sys.exit(main())
