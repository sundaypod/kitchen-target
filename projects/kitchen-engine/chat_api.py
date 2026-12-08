from typing import List, Dict, Any
from dataclasses import dataclass
import json


@dataclass
class Order:
    order_id: str
    model: str
    passed: bool
    content: str


class GChatSimulator:
    def __init__(self, orders: List[Order] = None):
        self.orders = orders or []

    def send_message(self, message: str) -> str:
        if message == "/stats":
            return self.get_stats()
        return ""

    def get_stats(self) -> str:
        total_orders = len(self.orders)
        passed_orders = sum(1 for order in self.orders if order.passed)
        pass_rate = (passed_orders / total_orders * 100) if total_orders > 0 else 0

        model_stats = {}
        for order in self.orders:
            if order.model not in model_stats:
                model_stats[order.model] = {"total": 0, "passed": 0}
            model_stats[order.model]["total"] += 1
            if order.passed:
                model_stats[order.model]["passed"] += 1

        stats_text = f"""
Kitchen Engine Statistics
=========================

Total Orders Processed: {total_orders}
Overall Pass Rate: {pass_rate:.2f}%

Orders by Model:
"""

        for model, stats in sorted(model_stats.items()):
            model_pass_rate = (stats["passed"] / stats["total"] * 100) if stats["total"] > 0 else 0
            stats_text += f"  {model}: {stats['total']} orders ({model_pass_rate:.2f}% pass rate)\n"

        return stats_text.strip()
