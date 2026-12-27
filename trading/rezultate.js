/* Generat automat de scripts/paper_bots.py. Nu edita de mână. */
window.TRADING_DATA = {
 "updated": "27 dec, 22:37",
 "period": "27 decembrie",
 "sources": [
  {
   "id": "bot-trend-btc",
   "handle": "",
   "name": [
    "Trend",
    "BTC"
   ],
   "full": "ema_trend · BTC",
   "role": "Cumpără BTC când EMA 20 taie în sus EMA 50 și prețul e peste EMA 200; vinde la cross invers sau la stop.",
   "brief": [
    "Capital: 100,00 USDT (+0,00%), pornit cu 100 USDT pe 5 decembrie 2026.",
    "Fără poziție deschisă acum.",
    "Tranzacții închise: 0. Scădere maximă: 0,0%.",
    "Reper din backtest: +24% în ~3 ani, scădere maximă 15,2%."
   ],
   "note": "Bani simulați (paper trading) pe prețuri reale de la Binance, cu comision și slippage. Nimic de aici nu este o recomandare de investiții.",
   "days": [
    [
     "Duminică, 27 decembrie",
     [
      [
       "22:37",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 50.198,70. EMA 20 peste EMA 50, preț sub EMA 200. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2137286787163226134"
      ]
     ]
    ]
   ]
  },
  {
   "id": "bot-ichi-eth",
   "handle": "",
   "name": [
    "Ichimoku",
    "ETH"
   ],
   "full": "ema_ichi · BTC → ETH",
   "role": "Urmărește graficul BTC (ema_trend + preț deasupra norului Ichimoku) și tranzacționează ETH.",
   "brief": [
    "Capital: 100,00 USDT (+0,00%), pornit cu 100 USDT pe 5 decembrie 2026.",
    "Fără poziție deschisă acum.",
    "Tranzacții închise: 0. Scădere maximă: 0,0%.",
    "Reper din backtest: +63% în ~3 ani, scădere maximă 13,4%."
   ],
   "note": "Bani simulați (paper trading) pe prețuri reale de la Binance, cu comision și slippage. Nimic de aici nu este o recomandare de investiții.",
   "days": [
    [
     "Duminică, 27 decembrie",
     [
      [
       "22:37",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.607,56. EMA 20 peste EMA 50, preț sub EMA 200, deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2137286787167420438"
      ]
     ]
    ]
   ]
  },
  {
   "id": "bot-ichi-btc",
   "handle": "",
   "name": [
    "Ichimoku",
    "BTC"
   ],
   "full": "ema_ichi · BTC",
   "role": "ema_trend pe BTC, dar cumpără doar dacă prețul e și deasupra norului Ichimoku.",
   "brief": [
    "Capital: 100,00 USDT (+0,00%), pornit cu 100 USDT pe 5 decembrie 2026.",
    "Fără poziție deschisă acum.",
    "Tranzacții închise: 0. Scădere maximă: 0,0%.",
    "Reper din backtest: +37% în ~3 ani, scădere maximă 11,7%."
   ],
   "note": "Bani simulați (paper trading) pe prețuri reale de la Binance, cu comision și slippage. Nimic de aici nu este o recomandare de investiții.",
   "days": [
    [
     "Duminică, 27 decembrie",
     [
      [
       "22:37",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 50.198,70. EMA 20 peste EMA 50, preț sub EMA 200, deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2137286787171614742"
      ]
     ]
    ]
   ]
  },
  {
   "id": "bot-ichi-eth-regim",
   "handle": "",
   "name": [
    "Ichimoku+regim",
    "ETH"
   ],
   "full": "ema_ichi + regim · BTC → ETH",
   "role": "La fel ca Ichimoku ETH, dar cumpără doar dacă BTC e peste media pe ~50 de zile și media crește. Pornit pe 8 dec. 2026, ca să fie comparat cu Ichimoku ETH.",
   "brief": [
    "Capital: 100,00 USDT (+0,00%), pornit cu 100 USDT pe 5 decembrie 2026.",
    "Fără poziție deschisă acum.",
    "Tranzacții închise: 0. Scădere maximă: 0,0%.",
    "Reper din backtest: +60% în ~3 ani, scădere maximă 9,2%."
   ],
   "note": "Bani simulați (paper trading) pe prețuri reale de la Binance, cu comision și slippage. Nimic de aici nu este o recomandare de investiții.",
   "days": [
    [
     "Duminică, 27 decembrie",
     [
      [
       "22:37",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.607,56. EMA 20 peste EMA 50, preț sub EMA 200, deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2137286787175809043"
      ]
     ]
    ]
   ]
  },
  {
   "id": "bot-ichi-eth-eth-regim",
   "handle": "",
   "name": [
    "Ichimoku+regim",
    "ETH pe ETH"
   ],
   "full": "ema_ichi + regim · ETH",
   "role": "Ca Ichimoku+regim ETH, dar totul pe graficul ETH: semnalul, norul Ichimoku și filtrul de regim (ETH peste media pe ~50 de zile, în creștere). Pornit pe 8 dec. 2026.",
   "brief": [
    "Capital: 100,00 USDT (+0,00%), pornit cu 100 USDT pe 5 decembrie 2026.",
    "Fără poziție deschisă acum.",
    "Tranzacții închise: 0. Scădere maximă: 0,0%.",
    "Reper din backtest: +21% în ~3 ani, scădere maximă 14,7%."
   ],
   "note": "Bani simulați (paper trading) pe prețuri reale de la Binance, cu comision și slippage. Nimic de aici nu este o recomandare de investiții.",
   "days": [
    [
     "Duminică, 27 decembrie",
     [
      [
       "22:37",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.607,56. EMA 20 peste EMA 50, preț peste EMA 200, deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2137286787180003347"
      ]
     ]
    ]
   ]
  }
 ]
};
