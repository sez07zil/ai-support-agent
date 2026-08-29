from app.rag.store import ChromaStore


def test_query_expansion_adds_password_support_terms_for_german_question() -> None:
    query = ChromaStore._expand_query("wie andere ich mien passwort")

    assert "wie andere ich mien passwort" in query
    assert "password reset" in query


def test_query_expansion_adds_vpn_support_terms_for_german_question() -> None:
    query = ChromaStore._expand_query("wie andere ich mien vpn")

    assert "VPN connection reconnect" in query
