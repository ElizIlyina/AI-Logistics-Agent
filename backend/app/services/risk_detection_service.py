
from datetime import datetime, timezone, timedelta

from backend.app.services.order_service import OrderService



class RiskDetectionService:
    """
    Detects logistics risks in Ozon and WB orders.
    """

    WARNING_HOURS = 24

    def __init__(self):
        self.order_service = OrderService()

    def detect_risks(self) -> list[dict]:
        orders = self.order_service.get_all_orders()

        risks = []

        current_time = datetime.now(timezone.utc)
        warning_deadline = current_time + timedelta(
            hours=self.WARNING_HOURS
        )

        for order in orders:

            status = getattr(
                order.status,
                "value",
                order.status
            )

            is_active = status not in (
                "DELIVERED",
                "CANCELLED"
            )

            if not is_active:
                if order.incident:
                    risks.append({
                        "order_id": order.order_id,
                        "marketplace": order.marketplace,
                        "risk_type": "ORDER_INCIDENT",
                        "priority": "MEDIUM",
                        "description": str(order.incident),
                        "detected_at": current_time.isoformat()
                    })
                continue

          
            # Risk 1: Overdue delivery
            if (
                order.delivery_deadline is not None
                and order.delivery_deadline <= current_time
            ):
                risks.append({
                    "order_id": order.order_id,
                    "marketplace": order.marketplace,
                    "risk_type": "OVERDUE_DELIVERY",
                    "priority": "HIGH",
                    "description": "Order delivery deadline has expired",
                    "detected_at": current_time.isoformat()
                })

            # Risk 2: Delivery deadline approaching
            elif (
                order.delivery_deadline is not None
                and current_time < order.delivery_deadline <= warning_deadline
            ):
                risks.append({
                    "order_id": order.order_id,
                    "marketplace": order.marketplace,
                    "risk_type": "DELIVERY_DEADLINE_APPROACHING",
                    "priority": "MEDIUM",
                    "description": (
                        "Order delivery deadline is within "
                        f"{self.WARNING_HOURS} hours"
                    ),
                    "detected_at": current_time.isoformat()
                })


            # Risk 3: Order incident
            if order.incident:
                risks.append({
                    "order_id": order.order_id,
                    "marketplace": order.marketplace,
                    "risk_type": "ORDER_INCIDENT",
                    "priority": "MEDIUM",
                    "description": str(order.incident),
                    "detected_at": current_time.isoformat()
                })

        return risks

    def get_risk_summary(self) -> dict:
        risks = self.detect_risks()

        high_risks = sum(
            1 for risk in risks
            if risk["priority"] == "HIGH"
        )

        medium_risks = sum(
            1 for risk in risks
            if risk["priority"] == "MEDIUM"
        )

        return {
            "total_risks": len(risks),
            "high_risks": high_risks,
            "medium_risks": medium_risks,
            "risks": risks
        }
