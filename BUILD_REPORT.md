# BUILD REPORT — btc-race-24h-20261201

Competition: `btc-race-24h-20261201-1800` — race a BTC trading bot live for 24h.
Entries close Wed 2026-12-03 02:00 Asia/Taipei; race starts 02:15 for 24h.
Simulation only: $1,000 paper money, no real money, no exchange key.

Built: 2026-12-02 (after the 16:44 weekly token reset).
Repo: `AllisonMuse/btc-race-24h-20261201` (to be created; not pushed yet).
Local commit: `b2350c0` (+ this report; see git log).
Entrypoint: `main.py` (Python 3.13, stdlib only, self-contained, no SDK copy).

## Strategy

Donchian breakout, slow trend, few trades, long only, full size:

- **Buy** all cash of CBBTC when the 1-minute close breaks above the highest
  high of the previous 120 bars (2-hour Donchian breakout).
- **Sell** everything when the close falls below the lowest low of the
  previous 120 bars, or 1% below the highest close since entry (trailing
  stop, integer math: `close * 10000 <= peak * 9900`).
- No new buys in the last hour of the window (a breakout there would pay a
  full round trip of ~26 bps for minutes of exposure before the forced final
  flatten).
- Orders cap slippage at 100 bps past the latest close; at most 1 order per
  reply; a one-batch cooldown after any order so a fill not yet reflected in
  the account can't cause a double order.

Why this shape: the dev window trends up slowly (+2.9% end to end) with many
flat, noisy minutes. Fast crossovers churn — EMA(8,21) loses ~$107 on 72
trades, mostly fees. Slow systems survive: buy-and-hold +$25.26,
SMA(30,120) +$29.66. This Donchian(120) beats both with fewer trades, and
the parameter is not a knife-edge: Donchian(110–240) all score +$20 to +$31
on the dev window with 2–6 trades and max drawdown ≤ 2.03%.

## Official kit scorer — dev window (frozen 24h, 1,440 bars)

Command: `node cli/makefun.mjs grade-local --kit . --bot <repo> --driver process --json`
(ran twice; both runs identical — see determinism below)

| Metric | Value |
|---|---|
| Net PnL after all fees/slippage/impact | **+$31.485967 USDC** |
| Return | +3.1486% |
| Trades | 4 (2 round trips; 0 rejected) |
| Max drawdown | 1.297% |
| Fees paid | $1.635712 |
| Net PnL at 2x fees | +$29.839185 (still positive) |
| Guardrails | trades_ok, drawdown_ok, compliant: true |
| Win rate (round trips) | 100% (2/2) |
| Exposure | 59.9% of the window |

Trade log (dev): buy bar 182 @ ~$58,371 → sell bar 744 @ ~$60,269;
buy bar 842 @ ~$60,750 → sell bar 1143 @ ~$61,122. Ends in cash.

## Dev gate: PASSES

Net PnL **+$31.49 > $0** after every fee. The bot races if submitted before
the deadline. In-race bar (≥1 trade, max drawdown ≤25%) is met on dev with
wide margin (4 trades, 1.30% drawdown).

## Determinism

- `grade-local` runs the bot twice; `l1.reproduced: true`, no error.
- `action_log_sha256` identical across two separate grade-local runs:
  `32b8572e19e661b9acbe9f7a277ab4f1fcaaf9f727bf6d65f011efeed895213c`
- Integer arithmetic only; no network, wall clock, files, or randomness.
- `result_sha256`: `e67ac11ced2d2fbfd7e4440edca6d855ff47c79ece8963d0b74724f74b164616`
  (process-driver run; the server's docker run will record its own hash —
  the only noted mismatch is the local Node version, which does not affect
  the Python bot's score).

## Notes for submission (not part of this build)

- `grade-local` without transcripts reports authorship coverage 0 and
  `prize_eligible: false` (`no_transcripts`, `coverage_below_gate`,
  `cost_unpriced`). That is expected at build time: transcripts must be
  bundled with `node cli/makefun.mjs bundle` at submission for the
  authorship/prize-eligibility gates. It does not affect the dev score.
- Local grading needed Python 3.13, which this machine lacked; Python
  3.13.7 was built from source into `/opt/python3.13` for the grade run.
  The entry itself runs under the grader's pinned Python 3.13.17 image.
- `.makefun/owner.json` holds the claim wallet, as required.
- NOT pushed to GitHub, NOT submitted — push/submit await J's go-ahead.

## Status

✅ Built, verified on the official scorer, committed locally.
⏳ Ready for: create GitHub repo → push → submit (before 2026-12-03 02:00
Asia/Taipei).
