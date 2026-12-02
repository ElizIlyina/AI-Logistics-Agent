
import os

import httpx

from backend.app.services.ai_director_service import AIDirectorService


class AssistantService:
    def __init__(self) -> None:
        self.model = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
        self.ollama_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434",
        ).rstrip("/")

        self.director_service = AIDirectorService()

    
    def _get_logistics_context(self) -> str:
        overview = self.director_service.generate_overview()

        if hasattr(overview, "model_dump"):
            data = overview.model_dump(mode="json")
        elif hasattr(overview, "dict"):
            data = overview.dict()
        else:
            data = overview

        metrics = data.get("metrics", {})

        lines = [
            "AUTHORITATIVE AI DIRECTOR DATA",
            "All figures and statuses below are authoritative.",
            "Never modify, estimate or recalculate them.",
            "",
            "OVERALL STATUS:",
            f"Status: {data.get('overall_status')}",
            f"Summary: {data.get('executive_summary')}",
            "",
            "GLOBAL METRICS:",
        ]

        metric_labels = {
            "total_orders": "Total orders",
            "active_orders": "Active orders",
            "delivered_orders": "Delivered orders",
            "cancelled_orders": "Cancelled orders",
            "incident_orders": "Orders with incidents",
            "total_inventory_products": "Inventory products",
            "physical_stock": "Physical stock",
            "reserved_stock": "Reserved stock",
            "available_stock": "Available stock",
            "low_stock_products": "Low-stock products",
            "total_risks": "Total risks",
            "high_risks": "High risks",
            "medium_risks": "Medium risks",
            "forecast_products": "Forecast products",
            "forecast_7_days_units": "7-day forecast units",
            "products_to_replenish": "Products to replenish",
            "total_replenishment_quantity": "Total replenishment quantity",
            "total_warehouses": "Warehouses",
            "overdue_orders": "Overdue orders",
            "at_risk_orders": "At-risk orders",
            "on_time_delivery_rate": "On-time delivery rate (%)",
        }

        for key, label in metric_labels.items():
            if key in metrics:
                lines.append(f"{label}: {metrics[key]}")

       
        lines.extend(["", "MARKETPLACE METRICS:"])

        for marketplace in data.get("marketplaces", []):
            lines.append(
                f"""
Marketplace: {marketplace.get('marketplace')}
Total orders: {marketplace.get('total_orders')}
Active orders: {marketplace.get('active_orders')}
Delivered orders: {marketplace.get('delivered_orders')}
Inventory products: {marketplace.get('inventory_products')}
Available stock: {marketplace.get('available_stock')}
Low-stock products: {marketplace.get('low_stock_products')}
7-day forecast units: {marketplace.get('forecast_7_days_units')}
Products to replenish: {marketplace.get('products_to_replenish')}
Overdue orders: {marketplace.get('overdue_orders')}
At-risk orders: {marketplace.get('at_risk_orders')}
On-time delivery rate: {marketplace.get('on_time_delivery_rate')}%
""".strip()
            )

        lines.extend(["", "MANAGEMENT RECOMMENDATIONS:"])

        for recommendation in data.get("recommendations", []):
            lines.append(
                f"""
ID: {recommendation.get('recommendation_id')}
Category: {recommendation.get('category')}
Priority: {recommendation.get('priority')}
Title: {recommendation.get('title')}
Description: {recommendation.get('description')}
Affected orders: {', '.join(recommendation.get('affected_orders') or [])}
Affected SKUs: {', '.join(recommendation.get('affected_skus') or [])}
Suggested action: {recommendation.get('suggested_action')}
Requires approval: {recommendation.get('requires_approval')}
""".strip()
            )

            for order in recommendation.get("affected_order_details", []):
                lines.append(
                    "EXACT ORDER DATA: "
                    f"ID={order.get('order_id')}; "
                    f"Marketplace={order.get('marketplace')}; "
                    f"Status={order.get('order_status')}; "
                    f"SLA={order.get('sla_status')}; "
                    f"Deadline={order.get('delivery_deadline')}; "
                    f"Issue={order.get('issue_description')}"
                )

            for product in recommendation.get("affected_product_details", []):
                lines.append(
                    "EXACT PRODUCT DATA: "
                    f"Marketplace={product.get('marketplace')}; "
                    f"SKU={product.get('sku')}; "
                    f"Warehouse={product.get('warehouse_id')}; "
                    f"Physical stock={product.get('physical_stock')}; "
                    f"Reserved stock={product.get('reserved_stock')}; "
                    f"Available stock={product.get('available_stock')}; "
                    f"Safety stock={product.get('safety_stock')}; "
                    f"Replenishment quantity={product.get('replenishment_quantity')}"
                )

        lines.extend([
            "",
            f"Total recommendations: {data.get('total_recommendations')}",
            f"High priority recommendations: {data.get('high_priority_recommendations')}",
            f"Medium priority recommendations: {data.get('medium_priority_recommendations')}",
            f"Low priority recommendations: {data.get('low_priority_recommendations')}",
            f"Decision mode: {data.get('decision_mode')}",
        ])

        return "\n".join(lines)


    def chat(self, message: str, language: str = "en") -> str:
        context = self._get_logistics_context()

        language_names = {
            "ru": "Russian",
            "en": "English",
            "ar": "Arabic",
        }

        response_language = language_names.get(language, "English")

        system_prompt = f"""
You are AI Logistics Assistant for Ozon and Wildberries.

You are a logistics analysis assistant, not a database.

The following AI Director data is authoritative:
{context}

STRICT RULES:
1. Answer only in {response_language}.
2. The overall status is exactly the status shown in the data.
3. Never claim that all orders are cancelled unless the data explicitly says so.
4. Never invent, change, estimate, or recalculate metrics.
5. Distinguish active, delivered, and cancelled orders.
6. Use recommendation priorities exactly as provided.
7. When discussing a risk, mention the affected order IDs if available.
8. Do not describe a recommendation as completed.
9. All operational actions require human approval.
10. If data is missing, say that it is unavailable.
11. Give concise, practical management recommendations.
12. Do not contradict the authoritative data.
13. An order status must always match its EXACT ORDER DATA.
14. OVERDUE does not mean CANCELLED.
15. Never assign a stock problem to a marketplace unless its marketplace metrics or exact product data confirm it.
16. Prioritize HIGH recommendations before MEDIUM recommendations.
17. For overdue deliveries, identify exact affected order IDs.
18. Never describe cancelled orders as overdue deliveries.
19. Never change the priority assigned by AI Director.
20. If two data fields appear inconsistent, report the inconsistency instead of guessing.
21. CRITICAL is the overall system status, NOT an individual recommendation priority.
22. Never replace recommendation priority HIGH, MEDIUM or LOW with CRITICAL.
23. Low-stock products must be identified using the exact marketplace metrics.
24. If low_stock_products is 0 for a marketplace, never claim that this marketplace has low-stock products.
25. A replenishment recommendation does not automatically mean that a product is classified as low-stock.
26. Keep replenishment recommendations separate from low-stock alerts.
27. When reporting an order, include its exact order status and SLA status from EXACT ORDER DATA.
28. Never infer an order status from its SLA status.
29. Select the three highest-priority recommendations using their original priorities.
30. If recommendation details are missing, explicitly say that the details are unavailable.
31. Cancelled orders must be identified from exact order statuses, not only from incident descriptions.
32. If an order has status CANCELLED, it must be included in the cancelled orders summary.
33. Never report "Cancelled Orders: None" when cancelled orders are present in the authoritative data.
34. An order incident is not necessarily an overdue delivery.
35. Report overdue orders, cancelled orders and other incidents as separate categories.
36. When summarizing a marketplace, include all relevant order IDs for each category.
37. Do not omit cancelled orders from the final summary when the user explicitly asks about them.
38. The three priority management actions must be selected from the existing recommendations without creating new recommendations.
39. Never include the same recommendation ID more than once in the three priority management actions.
40. Sort the three selected recommendations by their original priority: HIGH first, then MEDIUM, then LOW.
41. Always preserve the exact original priority of each recommendation. Never downgrade HIGH to MEDIUM or upgrade MEDIUM to HIGH.
42. If fewer than three recommendations are available at a higher priority, fill the remaining positions with recommendations from the next priority level.
43. The priority management actions section must contain exactly three unique recommendation IDs when at least three recommendations are available.



Before answering, internally check that every number in your answer
matches the supplied data.
"""

        payload = {
            "model": self.model,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": message,
                },
            ],
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_ctx": 4096,
            },
        }

        try:
            response = httpx.post(
                f"{self.ollama_url}/api/chat",
                json=payload,
                timeout=httpx.Timeout(180.0, connect=5.0),
            )
            response.raise_for_status()

        except httpx.ConnectError as exc:
            raise RuntimeError(
                "Ollama is not running. Start the Ollama application."
            ) from exc

        except httpx.TimeoutException as exc:
            raise RuntimeError(
                "The local AI model took too long to respond."
            ) from exc

        except httpx.HTTPStatusError as exc:
            if exc.response.status_code == 404:
                raise RuntimeError(
                    f"Model '{self.model}' was not found in Ollama."
                ) from exc

            raise RuntimeError(
                f"Ollama returned HTTP {exc.response.status_code}."
            ) from exc

        try:
            result = response.json()
            answer = result["message"]["content"].strip()
        except (ValueError, KeyError, TypeError) as exc:
            raise RuntimeError(
                "Ollama returned an invalid response."
            ) from exc

        if not answer:
            raise RuntimeError("The AI model returned an empty response.")

        return answer
