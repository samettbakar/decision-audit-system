# SENSE – Parameter-Change Agent

A planning agent that tells you whether each parameter change in your supply plan actually paid off. It's part of SENSE, my personal multi-agent system for planning work.

## The problem

Forecast Value Added (FVA) checks whether planner edits to the forecast improve accuracy. But a lot of planner judgement never touches the forecast. It goes into parameters: buffer / days of cover, safety stock, lead time. Those changes move real stock and real money, and standard FVA doesn't see them.

## What the agent does

- Finds parameter changes that add demand the forecast doesn't show.
- Gives each change a verdict on its real outcome: **paid off** or **did not pay off**, in units and in dollars.
- Puts its own recommended quantity next to the planner's and shows the profit / loss of both.
- Measures forecast value added at product × store level.
- Works with whatever data a company has. If a table is missing, it skips that analysis and says so instead of failing.

## Why it matters

- Shows the stock and the money tied up by parameter changes that didn't sell.
- Gives planners a defensible number rather than just an alarm.
- Covers the gap between forecast-side analysis and supply-side decisions.

## Where it can be used

- Retail and apparel / footwear replenishment and allocation teams.
- S&OP / IBP reviews: which overrides and parameter changes are worth keeping.
- Next to planning platforms (o9, Kinaxis, SAP IBP, Blue Yonder) as a diagnostic layer, without changing the platform.

## First results – open data

Data: Mendeley "Retail Transactions and Stocks Data" (CC BY 4.0), footwear and apparel, 40 stores, 36 weeks, tested at subcategory × store level (765 series).
Real: sales, stock, unit cost and price. **Simulated:** planner and parameter changes (public data has none). **Derived:** shipments, from stock movement. Each change is measured over 2 weeks after the product reaches the store. Amounts are in USD.

- 184 parameter increases measured: none sold an extra unit within 2 weeks.
- 112 never reached the shelf (no shipment that week).
- The 72 that reached the shelf added 160 units that didn't sell: **$7,275 tied up at cost**. Those stores already held more than 20 weeks of sales (median 22).
- Agent vs. planner quantity (test): agent better in 69 of 179 scored cases, equal in 85, worse in 25.

The sales and stock response is real; the changes are not real planner decisions. Real-world rates need company data.

## Status

Working prototype. Looking to test it on real planning data (a forecast table and a parameter change log, anonymized).

## Contact

Samet – www.linkedin.com/in/sametbakar
