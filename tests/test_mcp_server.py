from __future__ import annotations

from src.mcp_server import handle_rpc, verify_fincen_boi


def test_mcp_fincen() -> None:
    out = verify_fincen_boi(6000, 5000, 1750000, 5)
    assert out["effective_bps"] == 3000
    assert out["ubo_reportable"] is True
    assert out["aml_ctr_or_smurf_alert"] is True
    assert out["penalty_cents"] == 295500
    rpc = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert "result" in rpc
