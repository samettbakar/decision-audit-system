# Decision Audit System: Did the stock decision pay off?

Independent project, live · November–December 2026 · [Türkçe](README.tr.md)

**[See it live](https://samettbakar.github.io/decision-audit-system/)**

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/decision-audit-dark.svg">
  <img src="assets/decision-audit-light.svg" alt="A planner's stock increase is checked twice. Is the reason true? 55 of 56 synthetic test cases judged correctly. Did it sell? 184 simulated increases tied up $7,275. A human makes the final call." width="100%">
</picture>

## Where it started

A planner raises or lowers the planning system's demand forecast. In my experience, the system acts like a brake here: with a forecast of 100, it pulls the planner's 120 back to 110, and an 80 up to 90. It records the change, but it doesn't know why the planner made it or whether the written reason is true.

The planner can also write the increase the system cut into another setting, such as safety stock or days of cover, and the forecast report doesn't show it. The reason field is often left empty, or doesn't say what the real reason was.

That leaves two questions. Was the reason the planner wrote correct? When a planner changed the demand forecast of an AI-based planning system, did that change bring sales?

I have 10+ years of experience in retail, and I used to make these changes myself. Where I worked, too, the reason field was filled in with the same sentence every week, or with a line nobody could challenge, like "senior management decision". I also talked to other planners and got their answers; they described the same picture for the reason field. I built this system to answer these two questions.

## How it works

1. **Compares:** Puts the system's forecast, the planner's number, the final forecast and actual sales side by side. Shows whether raising or lowering the forecast made it better.
2. **Finds:** Picks out increases that were written into other settings and don't show in the forecast.
3. **Checks the reason:** Searches Turkish and English meeting notes and emails for the reason written for the increase (hybrid RAG). AI reads the evidence, fixed rules set the verdict: the reason is supported, contradicted, without evidence, or a generic phrase.
4. **Calculates the result:** Follows the increase for two weeks and shows the units sold, the units left over and the profit or loss in dollars. Puts its own recommended quantity next to the planner's.
5. **Asks for approval:** Recommends keeping or reverting the increase; a person makes the final decision. If forecast data is missing, it makes no recommendation. Every decision goes into a log that can't be changed from inside the system.

## Was the reason right? The AI test

I asked three AI models "Is the reason for this increase sound?" on 56 cases written for the test, with the correct answers fixed beforehand. The model I chose was right in 55 on the first run; fixed rules without AI were right in 26. All three models got the same case wrong: the note supported the increase, but the increase was far bigger than the note supported. I added a size rule for this, and on 16 new cases the number of correct verdicts rose from 11 to 14.

## Did it bring sales? The cost test

I used 36 weeks of public data from 40 footwear and apparel stores. Sales, stock, cost and price are real; I added 184 stock increases for the test and derived shipments from stock movements. I measured only increases in this test. None brought extra sales within two weeks. 112 never reached a store. The 72 that did added 160 units that didn't sell and tied up $7,275 at purchase cost. These stores typically already held about 22 weeks of stock.

## Running as a service

I turned the reason check into an API with its own vector database and monitoring.

- **Vector search:** I moved search to PostgreSQL + pgvector, combined with BM25 through RRF, with identical results on all 55 searched test cases.
- **API:** FastAPI endpoints to audit a change, retrieve the evidence and check health, with input validation, API key protection and `/docs`. A person keeps the final say: the service never writes to the planning system.
- **Monitoring:** Langfuse tracks each model call's latency, tokens, cost estimate and errors, plus the scores of the 56 recorded test results.
- **Quality:** GitHub Actions runs the full test suite on every push.

Built with Docker in GitHub Codespaces. The code stays private because it includes the decision engine, the core of this project; I'm glad to walk you through it on a call.

## LLMOps & security

The AI agent is working: it audited 56 test cases and judged 55 correctly. The [live page](https://samettbakar.github.io/decision-audit-system/) shows the recorded results of those runs.

- **Release gate:** Before every release, GitHub Actions recounts the figures, tests read-only access and scans for keys. If a check fails, nothing is published.
- **Live check:** After every release, the figures are recounted on the live page.
- **Traceability:** Each release shows its version, data fingerprint and test log.
- **Model on record:** gemini-3.8-flash, temperature 0, about 431 tokens per case. A model change means running the 56 cases again.
- **Security:** My own assessment against the OWASP Top 10 for LLM applications is on the live page.
- **AWS:** I built and tested the AWS Lambda package.

## My role

I defined the problem, the scope and the success criteria, and I made the final decisions. I built the system with AI coding tools: Python, SQL, RAG, pgvector, FastAPI, Langfuse, Docker, MCP, Gemini API.

*Data: Jimmy Smith, "Retail Transactions and Stocks Data", Mendeley Data, CC BY 4.0 ([doi.org/10.17632/27x8mjm8k4.1](https://doi.org/10.17632/27x8mjm8k4.1)).*

## Contact

Samet – [www.linkedin.com/in/sametbakar](https://www.linkedin.com/in/sametbakar)
