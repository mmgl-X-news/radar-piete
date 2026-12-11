/* Generat automat de scripts/paper_bots.py. Nu edita de mână. */
window.TRADING_DATA = {
 "updated": "11 dec, 12:10",
 "period": "5–11 decembrie",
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
     "Sâmbătă, 5 decembrie",
     [
      [
       "21:52",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 42.266,05. EMA 20 sub EMA 50, preț sub EMA 200. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129302981382766592"
      ]
     ]
    ],
    [
     "Duminică, 6 decembrie",
     [
      [
       "19:03",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 46.416,87. EMA 20 sub EMA 50, preț sub EMA 200. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129622820819304449"
      ]
     ]
    ],
    [
     "Luni, 7 decembrie",
     [
      [
       "17:08",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 47.599,32. EMA 20 sub EMA 50, preț sub EMA 200. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129956139129896962"
      ]
     ]
    ],
    [
     "Marți, 8 decembrie",
     [
      [
       "22:21",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 47.684,17. EMA 20 sub EMA 50, preț sub EMA 200. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130397357018185731"
      ]
     ]
    ],
    [
     "Miercuri, 9 decembrie",
     [
      [
       "13:11",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 48.267,71. EMA 20 sub EMA 50, preț sub EMA 200. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130621269027061764"
      ]
     ]
    ],
    [
     "Joi, 10 decembrie",
     [
      [
       "21:34",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 47.240,03. EMA 20 sub EMA 50, preț sub EMA 200. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131110373204426757"
      ]
     ]
    ],
    [
     "Vineri, 11 decembrie",
     [
      [
       "12:10",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 46.304,68. EMA 20 sub EMA 50, preț sub EMA 200. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131330874166214662"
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
     "Sâmbătă, 5 decembrie",
     [
      [
       "21:52",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.288,06. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129302981386960896"
      ]
     ]
    ],
    [
     "Duminică, 6 decembrie",
     [
      [
       "19:03",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.436,38. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129622820823498753"
      ]
     ]
    ],
    [
     "Luni, 7 decembrie",
     [
      [
       "17:08",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.479,21. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129956139134091266"
      ]
     ]
    ],
    [
     "Marți, 8 decembrie",
     [
      [
       "22:21",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.435,09. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130397357022380035"
      ]
     ]
    ],
    [
     "Miercuri, 9 decembrie",
     [
      [
       "13:11",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.438,15. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130621269031256068"
      ]
     ]
    ],
    [
     "Joi, 10 decembrie",
     [
      [
       "21:34",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.457,12. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131110373208621061"
      ]
     ]
    ],
    [
     "Vineri, 11 decembrie",
     [
      [
       "12:10",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.433,89. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131330874170408966"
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
     "Sâmbătă, 5 decembrie",
     [
      [
       "21:52",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 42.266,05. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129302981391155200"
      ]
     ]
    ],
    [
     "Duminică, 6 decembrie",
     [
      [
       "19:03",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 46.416,87. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129622820827693057"
      ]
     ]
    ],
    [
     "Luni, 7 decembrie",
     [
      [
       "17:08",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 47.599,32. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2129956139138285570"
      ]
     ]
    ],
    [
     "Marți, 8 decembrie",
     [
      [
       "22:21",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 47.684,17. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130397357026574339"
      ]
     ]
    ],
    [
     "Miercuri, 9 decembrie",
     [
      [
       "13:11",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 48.267,71. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130621269035450372"
      ]
     ]
    ],
    [
     "Joi, 10 decembrie",
     [
      [
       "21:34",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 47.240,03. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131110373212815365"
      ]
     ]
    ],
    [
     "Vineri, 11 decembrie",
     [
      [
       "12:10",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul BTC: 46.304,68. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131330874174603270"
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
     "Marți, 8 decembrie",
     [
      [
       "22:21",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.435,09. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130397357030768640"
      ]
     ]
    ],
    [
     "Miercuri, 9 decembrie",
     [
      [
       "13:11",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.438,15. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130621269039644673"
      ]
     ]
    ],
    [
     "Joi, 10 decembrie",
     [
      [
       "21:34",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.457,12. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131110373217009666"
      ]
     ]
    ],
    [
     "Vineri, 11 decembrie",
     [
      [
       "12:10",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.433,89. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131330874178797571"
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
     "Marți, 8 decembrie",
     [
      [
       "22:21",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.435,09. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130397357034962944"
      ]
     ]
    ],
    [
     "Miercuri, 9 decembrie",
     [
      [
       "13:11",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.438,15. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2130621269043838977"
      ]
     ]
    ],
    [
     "Joi, 10 decembrie",
     [
      [
       "21:34",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.457,12. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131110373221203970"
      ]
     ]
    ],
    [
     "Vineri, 11 decembrie",
     [
      [
       "12:10",
       "Raport",
       "Capital 100,00 USDT · +0,00%",
       "Fără poziție. Prețul ETH: 1.433,89. EMA 20 sub EMA 50, preț sub EMA 200, nu deasupra norului Ichimoku, filtrul de regim nu permite cumpărări. Aștept un cross în sus al EMA 20 peste EMA 50.",
       "2131330874182991875"
      ]
     ]
    ]
   ]
  }
 ]
};
