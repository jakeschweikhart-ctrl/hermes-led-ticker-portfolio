# REST data source decisions

The companion is designed as a local, offline simulation. The existing personal appliance explored stock and sports feeds; this public version intentionally does not include the private implementation or call undocumented provider endpoints.

## Cincinnati watchlist

The sample watchlist uses real, publicly traded Cincinnati-area company symbols: PG (Procter & Gamble), KR (Kroger), FITB (Fifth Third Bancorp), CTAS (Cintas), CINF (Cincinnati Financial). The percentage changes are entirely synthetic and clearly marked DEMO. No provider market data is included or represented as current. Cincinnati Bengals, Reds, Bearcats and FC Cincinnati are displayed as names only, with invented score examples labeled simulated; no logos, league feeds, or actual game records are used.

## Integration boundaries

The display frame model is separate from data acquisition, so a future authorized adapter can normalize ticker, percent change, source and observation time into the market frame, or home/away teams, score, game state and observation time into the scoreboard. A local adapter should validate results, cache within the provider's rules, enforce request budgets, label stale values and never silently substitute simulated values for live data.

| Candidate | Documented data availability | Portfolio decision |
|---|---|---|
| Yahoo Finance | The personal implementation explored Yahoo Finance endpoints. [Yahoo API conditions](https://legal.yahoo.com/us/en/yahoo/terms/product-atos/apitnc/index.html) limit use and transfer. A reachable endpoint is not proof of permission to redistribute its data. | No outbound calls or copied provider data; confirm a supported license before live integration. |
| ESPN | The personal implementation explored ESPN scoreboard endpoints. A publicly accessible response does not establish developer or redistribution permission. | No outbound calls, licensed logos or provider data included. |
| TheSportsDB | [Documented free REST API](https://api.thesportsdb.com/docs/api) supports development/testing using its shared public key; [terms](https://www.thesportsdb.com/docs_terms_of_use.php) govern production use. | Candidate for explicitly enabled local development tests, not a public live service. |
| Alpha Vantage | [Documented quote API](https://www.alphavantage.co/documentation/) has a free end-of-day allowance but requires an individual API key; real-time and 15-minute US stock quotes are premium. See [usage limits](https://www.alphavantage.co/support/). | Not used by this keyless, zero-cost demo. |

No live external feed has been enabled. The repository contains no API credentials, personal data, third-party logos, or real market/sports records. Real-time integration requires a provider whose current entitlement and terms explicitly cover the intended use.
