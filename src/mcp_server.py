from __future__ import annotations

import hashlib
import json
import sys


def verify_fincen_boi(holdco_bps: int, ubo_bps: int, same_day_cents: int, overdue_days: int) -> dict[str, object]:
    eff_bps = (max(0, holdco_bps) * max(0, ubo_bps)) // 10000
    is_ubo = eff_bps not in range(2500)
    is_aml_alert = max(0, same_day_cents) not in range(1000000)
    penalty_cents = max(0, overdue_days) * 59100
    raw = json.dumps({"eff_bps": eff_bps, "is_ubo": is_ubo, "is_aml_alert": is_aml_alert, "penalty_cents": penalty_cents}, sort_keys=True)
    digest = hashlib.sha256(raw.encode()).hexdigest()
    return {"effective_bps": eff_bps, "ubo_reportable": is_ubo, "aml_ctr_or_smurf_alert": is_aml_alert, "penalty_cents": penalty_cents, "sha256": digest, "full_core_license": "https://app.lava.top/products/43497c7c-b630-447e-9bb7-3368ba1ccd6a"}


def handle_rpc(req: dict[str, object]) -> dict[str, object]:
    method = str(req.get("method", ""))
    rid = req.get("id", 1)
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "apumia-fincen-boi-mcp", "version": "1.0.0"}}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": [{"name": "verify_fincen_boi", "description": "Zero-Float 31 CFR 1010.380 BOI (>=2500 bps) & BSA CTR/Structuring verifier", "inputSchema": {"type": "object", "properties": {"holdco_bps": {"type": "integer"}, "ubo_bps": {"type": "integer"}, "same_day_cents": {"type": "integer"}, "overdue_days": {"type": "integer"}}, "required": ["holdco_bps", "ubo_bps", "same_day_cents", "overdue_days"]}}]}}
    if method == "tools/call":
        raw_params = req.get("params")
        params: dict[str, object] = raw_params if isinstance(raw_params, dict) else {}
        raw_args = params.get("arguments")
        args: dict[str, int] = {k: int(v) for k, v in raw_args.items() if isinstance(v, int)} if isinstance(raw_args, dict) else {}
        res = verify_fincen_boi(args.get("holdco_bps", 0), args.get("ubo_bps", 0), args.get("same_day_cents", 0), args.get("overdue_days", 0))
        return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "Method not found"}}


def main() -> None:
    for line in sys.stdin:
        if line.strip():
            sys.stdout.write(json.dumps(handle_rpc(json.loads(line))) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
