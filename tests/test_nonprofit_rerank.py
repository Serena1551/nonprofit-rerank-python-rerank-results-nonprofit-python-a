from nonprofit_rerank import RankedResult, SearchDocument, rerank_nonprofit_results


class ReceiptFirstReranker:
    def rerank(self, query, candidates, top_k):
        assert query == "Where is my receipt?"
        assert len(candidates) == 3
        return [RankedResult(candidates[1], 0.98)]


def test_receipt_query_puts_receipt_document_first():
    documents = [
        SearchDocument("Shift", "Volunteer shift reminder", "volunteer_reminder"),
        SearchDocument("Receipt", "Donation receipt download", "donor_receipt"),
        SearchDocument("Report", "Campaign report", "campaign_report"),
    ]

    results = rerank_nonprofit_results("Where is my receipt?", documents, ReceiptFirstReranker())

    assert [item.kind for item in results] == ["donor_receipt"]
