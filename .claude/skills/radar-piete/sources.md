# Radar Piețe sources

The accounts read on X on every run, in this order (it is also the order of the objects in `SOURCES`). To add a source, add a row and fill in name and type from the X profile; `x_collect.py` reads the handles from this table.

| Handle on X | Name on phone (`name`) | `id` | Type (`role`) | Notes |
|---|---|---|---|---|
| @CryptoAici | Crypto / Aici | cryptoaici | Știri din economie, crypto, bursă și geopolitică | Long news posts in capitals, often ending in "Concluzia CryptoAici" and a line "Urmărește @cryptoaici…" (drop it). Often marks items as unconfirmed; keep that. Posts often, so the logged-out view may miss its oldest posts in the period. |
| @realdanielnita | Daniel / Nita | realdanielnita | Analist: crypto și bursa americană | Opinions on crypto and the US market. Some posts are for subscribers only, and many are promotions (Breakout, eToro, Black Friday codes): skip them and say so in `note`. Video posts link to YouTube: summarize only the X text. |
| @andreibratucu | Andrei / Bratucu | andreibratucu | Crypto, TradFi și macro · CryptoVineri | Long analyses some days, short "gm" questions on others. Announces lives at 19:00. |
| @blmihnea | BL / Mihnea | blmihnea | Crypto din 2017 · educație | Writes in English, often memes or quotes. Say honestly when it's only a meme; don't invent an opinion. Skip personal posts. |
| @ChifoiCristian | Cristian / Chifoi | chifoicristian | Rapoarte săptămânale de piață · The Liquidity Map | Posts in English: summarize in Romanian. Posts in bursts, some weeks not at all. |
| @MisterSpread | Mister / Spread | misterspread | Trader de peste 16 ani: FX, indici și BTC · ParadigmShift | Mixes English and Romanian; writes "Articles" (long posts). Skip giveaways and newsletter links. |
| @stefanstoean | Stefan / Stoean | stefanstoean | Co-fondator Pigli | BTC analyses, lives, and many promotions (BreakoutProp, OKX): skip the promotions. |
| @hobincus | Alexandru / Hobincu | hobincus | Trader · Market Opportunist | Writes in English: algo trading, tokenization. Skip short posts that are unclear without context. |
| @gbuhnici | George / Buhnici | gbuhnici | Jurnalist din 1997 · tehnologie, inovație, sustenabilitate | Rarely posts about markets; mostly tech/product reviews. Keep a review only if it's informative; skip sponsored/promotional posts. |
