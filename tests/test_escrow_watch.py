import sys, unittest
sys.path.insert(0, "src")
from escrow_watch import score, MOCK, parse_dex_pools
B = {"title":"t","reward_amount":10,"reward_coin_id":"usd-coin","deadline":"2099-01-01T00:00:00Z"}
class T(unittest.TestCase):
    def test_funded_stable_low(self):
        s = score(B, MOCK["market"], MOCK["escrow"]); self.assertEqual(s["verdict"], "LOW")
    def test_empty_escrow_high(self):
        e = {**MOCK["escrow"], "token_balance": 0, "recent_tx_count_sampled": 0, "last_activity_unix": None}
        s = score(B, MOCK["market"], e); self.assertGreaterEqual(s["risk_score"], 45)
    def test_depeg_flagged(self):
        m = {**MOCK["market"], "price_usd": 0.95}
        s = score(B, m, MOCK["escrow"]); self.assertTrue(any("depeg" in r["reason"] for r in s["reasons"]))
    def test_underfunded(self):
        e = {**MOCK["escrow"], "token_balance": 3}
        s = score(B, MOCK["market"], e); self.assertTrue(any("underfunded" in r["reason"] for r in s["reasons"]))
    def test_volatile_alt(self):
        b = {**B, "reward_coin_id": "some-alt"}
        m = {**MOCK["market"], "price_usd": 2.0, "change_24h_pct": 35, "volume_24h_usd": 1e5, "market_cap_usd": 1e9}
        s = score(b, m, MOCK["escrow"]); self.assertGreaterEqual(s["risk_score"], 30)
    def test_dex_liquidity_thin_flagged(self):
        m = {**MOCK["market"], "dex_liquidity_usd_top10_pools": 30.0}
        s = score(B, m, MOCK["escrow"])
        self.assertTrue(any("exit slippage" in r["reason"] for r in s["reasons"]))
    def test_dex_liquidity_healthy_zero(self):
        s = score(B, MOCK["market"], MOCK["escrow"])
        self.assertTrue(any("DEX exit liquidity healthy" in r["reason"] and r["points"] == 0
                            for r in s["reasons"]))
    def test_parse_dex_pools(self):
        payload = {"data": [
            {"attributes": {"name": "A/B", "reserve_in_usd": "100",
                            "volume_usd": {"h24": "5"}},
             "relationships": {"dex": {"data": {"id": "raydium"}}}},
            {"attributes": {"name": "C/D", "reserve_in_usd": 300,
                            "volume_usd": {"h24": 7}},
             "relationships": {"dex": {"data": {"id": "orca"}}}}]}
        out = parse_dex_pools(payload)
        self.assertEqual(out["dex_liquidity_usd_top10_pools"], 400)
        self.assertEqual(out["dex_volume_24h_usd_top10_pools"], 12)
        self.assertEqual(out["dex_top_pools"][0]["name"], "C/D")
    def test_expired(self):
        s = score({**B, "deadline": "2020-01-01T00:00:00Z"}, MOCK["market"], MOCK["escrow"])
        self.assertEqual(s["verdict"], "CRITICAL")
if __name__ == "__main__": unittest.main()
