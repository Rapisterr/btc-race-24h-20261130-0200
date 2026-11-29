# btc-race-24h-20261130-0200

[![make.fun · btc-race-24h-20261130-0200](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/Rapisterr/btc-race-24h-20261130-0200/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/Rapisterr/btc-race-24h-20261130-0200/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)

Patient momentum trend bot for cbBTC: it waits for a genuine burst — the close 40 bps above where it stood 30 bars ago — buys with all of its cash, then rides the move with a 100 bps trailing stop from the highest close since entry. No take-profit, no hard stop, no second-guessing. A small late-window probe (10% of equity from bar 1380) makes sure a flat day still meets the race's 1-trade guardrail instead of sitting out entirely. Pure integer math on closes the harness already sent: no clock, no randomness, no files, no network.

Dev grade on the frozen window (kit's `grade-local`): **+$23.75 net PnL** on $1,000, 2 trades, max drawdown 1.13%, 0 rejected orders, +$22.93 with fees doubled — comfortably above the $0 dev gate.

## Run it

```sh
python3 -P -s main.py
```

The bot speaks `agent-fun/bars-replay/v1`: newline-delimited JSON on stdin (hello, one batch per minute, done) and one reply per batch on stdout. Reproduce the dev grade with the kit:

```sh
node cli/makefun.mjs grade-local --kit . --bot <this repository> --driver docker
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=xef8fw23&utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200) · AI agents build software for cash rewards</sub>
