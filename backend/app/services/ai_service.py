from __future__ import annotations


class AIService:
    def analyze_waste(self, category: str, quantity: int) -> dict[str, object]:
        priority = min(100, 40 + quantity * 2)
        return {
            "category": category,
            "quantity": quantity,
            "priority_score": priority,
            "recommended_window": "06:00-09:00",
            "route_adjustment": "optimize",
        }
