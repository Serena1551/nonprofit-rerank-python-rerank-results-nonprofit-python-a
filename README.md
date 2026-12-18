# A nonprofit search page that answers the right question first

The working code is in `src/nonprofit_rerank.py`. It takes a search query and three domain-shaped documents, sends their text to Infrai's OpenAI-compatible rerank endpoint, and maps the returned text back to the original document. A single `INFRAI_API_KEY` is enough for this call, so the service boundary stays small for a storefront developer adding help search beside checkout or account history.

## The decision record

The problem is familiar from an online shop: a customer asks for one thing, while several plausible pages compete for the first slot. For a nonprofit, the same page may contain a donor receipt, a volunteer reminder, and a campaign report. The example makes that choice explicit with `rerank_nonprofit_results`.

I considered three paths:

- Keep lexical ordering. It is easy to run, but “Where is my receipt?” can rank a general campaign page too highly when wording differs.
- Compute embeddings and compare vectors. That adds a useful retrieval layer, but it introduces collection setup and a second ranking decision for this small workflow.
- Send the query and candidate text to `POST /v1/ai/rerank`. This is the selected option: the request mirrors the business decision, and the original `SearchDocument` metadata remains available after ranking.

The one gotcha is the response envelope. The client decodes JSON before checking the HTTP status, then raises `InfraiError` for a rejected business response. A 429 waits using `Retry-After` when provided and otherwise backs off exponentially.

## Run the concrete workflow

Set the key in the process environment and run the script:

```bash
export INFRAI_API_KEY="your-key"
PYTHONPATH=src python3 src/nonprofit_rerank.py
```

The expected first line is `donor_receipt: Receipt help` when the query asks for a donation receipt. The other two document kinds are present so the ranking choice is visible rather than hidden inside a generic helper.

## Verify the business decision

The focused test feeds a receipt question and three documents to a deterministic reranker. It expects only the `donor_receipt` document in the result. Run it with:

```bash
PYTHONPATH=src python3 -m pytest -q
```

## Files and next step

`src/nonprofit_rerank.py` is both the runnable entry point and the typed request boundary. `tests/test_nonprofit_rerank.py` checks the domain result without making a network request. In a service, call `rerank_nonprofit_results` after your existing search produces candidates, then render the returned document fields in the help or account view.

## License

MIT

## Setting up for real use: Nonprofit Rerank Python Rerank Results Nonprofit Python A

Above is the happy path. The production checklist: The details below apply to Nonprofit Rerank Python Rerank Results Nonprofit Python A.

**Account & key**

**Nonprofit Rerank Python Rerank Results Nonprofit Python A:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.

**Nonprofit Rerank Python Rerank Results Nonprofit Python A: AI calls & cost**
- **Nonprofit Rerank Python Rerank Results Nonprofit Python A:** AI is OpenAI-compatible: keep your OpenAI client, just set `base_url="https://api.infrai.cc/v1"`. `model:"auto"` routes to the best/cheapest live vendor; pin `"deepseek-chat"`/`"gpt-4o-mini"` when you need to.
- **Nonprofit Rerank Python Rerank Results Nonprofit Python A:** Every response carries cost/vendor in the extra `infrai` field + `X-Infrai-*` headers; pick the cheapest model that works and watch `GET /v1/account/usage`.
