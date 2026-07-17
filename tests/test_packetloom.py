from packetloom import Contact, earliest_route


def test_finds_earliest_arrival_with_waiting():
    result = earliest_route([Contact("a", "b", 10, 12), Contact("b", "c", 15, 20)], "a", "c", 0)
    assert result["success"] is True
    assert result["result"]["arrival"] == 20
    assert result["result"]["nodes"] == ["a", "b", "c"]


def test_rejects_unavailable_route():
    result = earliest_route([Contact("a", "b", 10, 12)], "a", "c")
    assert result == {"success": False, "error": "no route from 'a' to 'c'"}


def test_handles_same_node_and_bad_input():
    assert earliest_route([], "a", "a", 7)["result"]["arrival"] == 7
    result = earliest_route(["bad"], "a", "b")
    assert result["success"] is False
