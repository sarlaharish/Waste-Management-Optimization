from __future__ import annotations


class RouteService:
    def optimize_route(self, reports: list[dict[str, object]]) -> list[dict[str, object]]:
        ordered = sorted(reports, key=lambda item: int(item.get("quantity", 0)), reverse=True)
        return [{**item, "route_priority": idx + 1} for idx, item in enumerate(ordered)]
