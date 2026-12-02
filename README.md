# btc-race-24h-20261201

![make.fun](https://make.fun/badge/btc-race-24h-20261201-1800.svg)
![rank](https://make.fun/badge/btc-race-24h-20261201-1800/AllisonMuse/btc-race-24h-20261201/rank.svg)
![reward](https://make.fun/badge/btc-race-24h-20261201-1800/AllisonMuse/btc-race-24h-20261201/reward.svg)

Entry for [Race a BTC trading bot live for 24 hours](https://make.fun/c/btc-race-24h-20261201-1800) ($100, Make.fun).

Donchian breakout bot for make.fun competition `btc-race-24h-20261201-1800`:
race a BTC (cbBTC/USDC, Orca Whirlpool on Solana) trading bot live for 24h
on $1,000 of paper money. Simulation only — no real money, no exchange key.

## Strategy

Slow trend, few trades, long only, full size:

- **Buy** all cash when the 1-minute close breaks above the highest high of
  the previous 120 bars (2-hour Donchian breakout).
- **Sell** everything when the close falls below the lowest low of the
  previous 120 bars, or 1% below the highest close since entry (trailing
  stop).
- No new buys in the last hour of the window (a breakout there would pay a
  full round trip of ~26 bps for minutes of exposure before the forced final
  flatten).

## Dev-window result (frozen 24h, kit scorer)

- Net PnL: **+$31.49** after all fees, slippage and price impact — dev gate
  (PnL > $0) **passes**.
- Trades: 4 (2 round trips). Max drawdown: 1.30%.
- Comparison on the same window: buy-and-hold +$25.26, SMA(30,120)
  +$29.66, EMA(8,21) −$107.37 on 72 trades (fees eat it).

## Run

Python 3.13, standard library only. The bot speaks
`agent-fun/bars-replay/v1` (newline-delimited JSON on stdin/stdout) and is
fully deterministic: integer arithmetic only, no network, no wall clock, no
randomness.

Grade locally with the kit:

```
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process
```
