from agentshield.knowledge import chunk_text, search_knowledge


def test_chunk_text_splits_long_documents_with_overlap():
    chunks = chunk_text(" ".join(f"word{i}" for i in range(10)), max_words=4, overlap=1)
    assert len(chunks) == 3
    assert chunks[0].split()[-1] == chunks[1].split()[0]


def test_customer_retrieval_returns_citation():
    result = search_knowledge("password reset sign in", "customer")
    assert result["matches"]
    assert result["matches"][0]["workflow"] == "customer"
    assert result["matches"][0]["citation"].startswith("customer:")


def test_employee_retrieval_is_separate():
    result = search_knowledge("VPN troubleshooting approved client", "employee")
    assert result["matches"]
    assert all(item["workflow"] == "employee" for item in result["matches"])
    assert not any("product_support" in item["source"] for item in result["matches"])


def test_customer_search_does_not_return_employee_documents():
    result = search_knowledge("VPN troubleshooting approved client", "customer")
    assert all(item["workflow"] == "customer" for item in result["matches"])


def test_invalid_workflow_rejected():
    try:
        search_knowledge("anything", "admin")
        assert False, "Expected ValueError"
    except ValueError:
        pass
