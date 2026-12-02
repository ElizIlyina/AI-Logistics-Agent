

from datetime import datetime, timezone
from decimal import Decimal

from backend.app.schemas.ai_director import (
    AIDirectorOverview,
    DirectorMetrics,
    MarketplaceDirectorMetrics,
    DirectorRecommendation,
    DirectorAffectedOrder,
    DirectorAffectedProduct,
)

from backend.app.services.inventory_service import InventoryService
from backend.app.services.sales_analytics_service import SalesAnalyticsService
from backend.app.services.risk_detection_service import RiskDetectionService
from backend.app.services.forecast_service import ForecastService
from backend.app.services.replenishment_service import ReplenishmentService
from backend.app.services.warehouse_service import WarehouseService
from backend.app.services.delivery_sla_service import DeliverySLAService


def format_number(value):
    """
    Format numbers for human-readable recommendation text.

    Examples:
        51.142857 -> 51,14
        3.428571  -> 3,43
        75.0      -> 75
        None      -> —
    """
    if value is None:
        return "—"

    number = float(value)

    if number.is_integer():
        return str(int(number))

    return (
        f"{number:.2f}"
        .rstrip("0")
        .rstrip(".")
        .replace(".", ",")
    )


class AIDirectorService:
    """
    Aggregates logistics data and generates management recommendations.

    All calculations are delegated to existing domain services.
    Recommendations are advisory and require human approval.
    """

    def __init__(
        self,
        inventory_service=None,
        analytics_service=None,
        risk_service=None,
        forecast_service=None,
        replenishment_service=None,
        warehouse_service=None,
        delivery_service=None,
    ):
        self.inventory_service = (
            inventory_service or InventoryService()
        )
        self.analytics_service = (
            analytics_service or SalesAnalyticsService()
        )
        self.risk_service = (
            risk_service or RiskDetectionService()
        )
        self.forecast_service = (
            forecast_service or ForecastService()
        )
        self.replenishment_service = (
            replenishment_service or ReplenishmentService()
        )
        self.warehouse_service = (
            warehouse_service or WarehouseService()
        )
        self.delivery_service = (
            delivery_service or DeliverySLAService()
        )

    def generate_overview(self) -> AIDirectorOverview:
        generated_at = datetime.now(timezone.utc)

        # Collect data from existing domain services.
        inventory = self.inventory_service.get_all_inventory()
        analytics = self.analytics_service.get_overview()
        risks = self.risk_service.get_risk_summary()
        forecast = self.forecast_service.generate_forecast()

        replenishment = (
            self.replenishment_service.generate_recommendations()
        )

        warehouse = self.warehouse_service.generate_overview()
        delivery = self.delivery_service.get_overview()
        delivery_orders = self.delivery_service.get_delivery_orders()

        # Calculate total forecast demand for the next 7 days.
        forecast_7_days_units = sum(
            (
                item.forecast_7_days
                for item in forecast.forecasts
            ),
            Decimal("0"),
        )

        # Build marketplace metrics.
        marketplace_metrics = []

        for marketplace in ("OZON", "WB"):
            marketplace_analytics = (
                self.analytics_service.get_overview(
                    marketplace=marketplace
                )
            )

            marketplace_inventory = [
                item
                for item in inventory
                if item.marketplace == marketplace
            ]

            marketplace_forecasts = [
                item
                for item in forecast.forecasts
                if item.marketplace == marketplace
            ]

            marketplace_replenishment = [
                item
                for item in replenishment.recommendations
                if item.marketplace == marketplace
            ]

            marketplace_delivery = (
                self.delivery_service.get_overview(
                    marketplace=marketplace
                )
            )

            marketplace_forecast_7 = sum(
                (
                    item.forecast_7_days
                    for item in marketplace_forecasts
                ),
                Decimal("0"),
            )

            marketplace_metrics.append(
                MarketplaceDirectorMetrics(
                    marketplace=marketplace,
                    total_orders=marketplace_analytics["total_orders"],
                    active_orders=marketplace_analytics["active_orders"],
                    delivered_orders=marketplace_analytics["delivered_orders"],
                    inventory_products=len(marketplace_inventory),
                    available_stock=sum(
                        item.available_stock
                        for item in marketplace_inventory
                    ),
                    low_stock_products=sum(
                        1
                        for item in marketplace_inventory
                        if item.available_stock < item.safety_stock
                    ),
                    forecast_7_days_units=float(
                        marketplace_forecast_7
                    ),
                    products_to_replenish=sum(
                        1
                        for item in marketplace_replenishment
                        if item.replenishment_quantity > 0
                    ),
                    overdue_orders=marketplace_delivery.overdue_orders,
                    at_risk_orders=marketplace_delivery.at_risk_orders,
                    on_time_delivery_rate=(
                        marketplace_delivery.on_time_rate
                    ),
                )
            )

        # Generate management recommendations.
        recommendations = self._generate_recommendations(
            inventory=inventory,
            risks=risks["risks"],
            replenishment=replenishment.recommendations,
            delivery_orders=delivery_orders,
        )

        # Sort recommendations by priority.
        priority_order = {
            "HIGH": 0,
            "MEDIUM": 1,
            "LOW": 2,
        }

        recommendations.sort(
            key=lambda item: (
                priority_order[item.priority],
                item.category,
                item.recommendation_id,
            )
        )

        # Determine overall logistics status.
        high_risks = risks["high_risks"]

        if high_risks > 0 or delivery.overdue_orders > 0:
            overall_status = "CRITICAL"

        elif (
            risks["medium_risks"] > 0
            or delivery.at_risk_orders > 0
            or warehouse.low_stock_products > 0
            or replenishment.products_to_replenish > 0
        ):
            overall_status = "WARNING"

        else:
            overall_status = "HEALTHY"

        # Generate executive summary.
        if overall_status == "CRITICAL":
            executive_summary = (
                "Critical logistics issues detected. "
                "Immediate management attention is required."
            )

        elif overall_status == "WARNING":
            executive_summary = (
                "Logistics operations require attention. "
                "Review the recommendations and prevent potential disruptions."
            )

        else:
            executive_summary = (
                "Logistics operations are stable. "
                "No critical issues were detected by the current business rules."
            )

        # Aggregate logistics metrics.
        metrics = DirectorMetrics(
            total_orders=analytics["total_orders"],
            active_orders=analytics["active_orders"],
            delivered_orders=analytics["delivered_orders"],
            cancelled_orders=analytics["cancelled_orders"],
            incident_orders=analytics["incident_orders"],

            total_inventory_products=len(inventory),
            physical_stock=warehouse.physical_stock,
            reserved_stock=warehouse.reserved_stock,
            available_stock=warehouse.available_stock,
            low_stock_products=warehouse.low_stock_products,

            total_risks=risks["total_risks"],
            high_risks=risks["high_risks"],
            medium_risks=risks["medium_risks"],

            forecast_products=forecast.total_products,
            forecast_7_days_units=float(forecast_7_days_units),

            products_to_replenish=(
                replenishment.products_to_replenish
            ),
            total_replenishment_quantity=(
                replenishment.total_replenishment_quantity
            ),

            total_warehouses=warehouse.total_warehouses,

            overdue_orders=delivery.overdue_orders,
            at_risk_orders=delivery.at_risk_orders,
            on_time_delivery_rate=delivery.on_time_rate,
        )

        return AIDirectorOverview(
            generated_at=generated_at,
            overall_status=overall_status,
            executive_summary=executive_summary,
            metrics=metrics,
            marketplaces=marketplace_metrics,
            recommendations=recommendations,
            total_recommendations=len(recommendations),
            high_priority_recommendations=sum(
                1
                for item in recommendations
                if item.priority == "HIGH"
            ),
            medium_priority_recommendations=sum(
                1
                for item in recommendations
                if item.priority == "MEDIUM"
            ),
            low_priority_recommendations=sum(
                1
                for item in recommendations
                if item.priority == "LOW"
            ),
        )

    @staticmethod
    def _format_number(value):
        """
        Compatibility wrapper for number formatting.
        """
        return format_number(value)

    @staticmethod
    def _generate_recommendations(
        inventory,
        risks,
        replenishment,
        delivery_orders,
    ) -> list[DirectorRecommendation]:

        recommendations = []

        # Index delivery data by order ID.
        delivery_map = {
            item.order_id: item
            for item in delivery_orders
        }

        # Index replenishment data by marketplace and SKU.
        replenishment_map = {
            (item.marketplace, item.sku): item
            for item in replenishment
        }

        # ---------------------------------------------------------
        # 1. Group detected risks by type and marketplace.
        # ---------------------------------------------------------

        risk_groups = {}

        for risk in risks:
            key = (
                risk["risk_type"],
                risk["marketplace"],
            )

            risk_groups.setdefault(key, []).append(risk)

        risk_titles = {
            "OVERDUE_DELIVERY": "Overdue deliveries detected",
            "DELIVERY_DEADLINE_APPROACHING": (
                "Delivery deadlines approaching"
            ),
            "ORDER_INCIDENT": "Order incidents require attention",
        }

        for (risk_type, marketplace), group in risk_groups.items():

            priority = (
                "HIGH"
                if any(
                    item["priority"] == "HIGH"
                    for item in group
                )
                else "MEDIUM"
            )

            order_ids = sorted({
                item["order_id"]
                for item in group
            })

            order_details = []

            for risk in group:
                delivery_item = delivery_map.get(
                    risk["order_id"]
                )

                order_details.append(
                    DirectorAffectedOrder(
                        order_id=risk["order_id"],
                        marketplace=marketplace,
                        order_status=(
                            delivery_item.order_status
                            if delivery_item else "UNKNOWN"
                        ),
                        sla_status=(
                            delivery_item.sla_status
                            if delivery_item else None
                        ),
                        delivery_deadline=(
                            delivery_item.delivery_deadline
                            if delivery_item else None
                        ),
                        delay_hours=(
                            delivery_item.delay_hours
                            if delivery_item else None
                        ),
                        hours_until_deadline=(
                            delivery_item.hours_until_deadline
                            if delivery_item else None
                        ),
                        issue_description=risk.get("description"),
                    )
                )

            # Defaults ensure every risk type has complete data.
            expected_impact = (
                "Improved visibility and control of the detected risk."
            )

            if risk_type == "OVERDUE_DELIVERY":

                description = (
                    f"{len(order_ids)} overdue order(s) on {marketplace}. "
                    "Their delivery deadlines have expired."
                )

                suggested_action = (
                    f"Review the overdue orders on {marketplace} "
                    "and contact the responsible delivery teams "
                    "to resolve the delays."
                )

                rationale = (
                    "The delivery deadlines for these orders have expired. "
                    "Immediate review is required to reduce further delays "
                    "and potential SLA violations."
                )

                management_steps = [
                    f"Review overdue orders: {', '.join(order_ids)}.",
                    "Contact the responsible warehouse or delivery team.",
                    "Identify the reason for each delay.",
                    "Agree on corrective actions and monitor delivery status.",
                ]

                expected_impact = (
                    "Reduced delivery delays, faster resolution of overdue "
                    "orders and improved SLA performance."
                )

            elif risk_type == "DELIVERY_DEADLINE_APPROACHING":

                description = (
                    f"{len(order_ids)} order(s) on {marketplace} have "
                    "delivery deadlines approaching within 24 hours."
                )

                suggested_action = (
                    "Prioritize these orders and verify that packaging, "
                    "handover and delivery arrangements are progressing."
                )

                rationale = (
                    "These orders have delivery deadlines approaching "
                    "within the configured risk monitoring window. "
                    "Preventive action may reduce the likelihood of SLA violations."
                )

                management_steps = [
                    "Check the remaining time before each delivery deadline.",
                    "Verify the current order and fulfillment status.",
                    "Contact the responsible team if progress is blocked.",
                    "Monitor the orders until the delivery deadline is met.",
                ]

                expected_impact = (
                    "Reduced likelihood of orders becoming overdue."
                )

            elif risk_type == "ORDER_INCIDENT":

                incident_descriptions = sorted({
                    str(item.get("description"))
                    for item in group
                    if item.get("description")
                })

                description = (
                    f"{len(order_ids)} order incident(s) on {marketplace}. "
                    f"Incident details: {'; '.join(incident_descriptions)}"
                )

                suggested_action = (
                    "Review the incident details for each affected order "
                    "and determine whether further management action is needed."
                )

                rationale = (
                    "The RiskDetectionService identified incidents "
                    "associated with affected orders. Management review "
                    "is required to determine the appropriate follow-up."
                )

                management_steps = [
                    "Open each affected order.",
                    "Review the recorded incident description.",
                    "Determine whether the incident requires escalation.",
                    "Record the resolution or next management action.",
                ]

                expected_impact = (
                    "Improved visibility of order incidents and "
                    "clearer ownership of follow-up actions."
                )

            else:

                description = (
                    f"{len(order_ids)} affected order(s) on {marketplace}."
                )

                suggested_action = (
                    "Review the affected orders and investigate "
                    "the detected risk."
                )

                rationale = (
                    f"Detected by RiskDetectionService: {risk_type}. "
                    "The affected orders require management review."
                )

                management_steps = [
                    "Review the affected orders.",
                    "Investigate the cause of the detected risk.",
                    "Determine the corrective action.",
                ]

            recommendations.append(
                DirectorRecommendation(
                    recommendation_id=(
                        f"RISK-{marketplace}-{risk_type}"
                    ),
                    category="RISK",
                    priority=priority,
                    title=risk_titles.get(
                        risk_type,
                        "Logistics risk detected",
                    ),
                    description=description,
                    suggested_action=suggested_action,
                    marketplace=marketplace,
                    affected_orders=order_ids,
                    affected_order_details=order_details,
                    management_steps=management_steps,
                    expected_impact=expected_impact,
                    requires_approval=True,
                    rationale=rationale,
                )
            )

        # ---------------------------------------------------------
        # 2. Identify low-stock products and replenishment needs.
        # ---------------------------------------------------------

        for item in inventory:

            key = (
                item.marketplace,
                item.sku,
            )

            replenishment_item = replenishment_map.get(key)

            is_low_stock = (
                item.available_stock < item.safety_stock
            )

            replenishment_quantity = (
                replenishment_item.replenishment_quantity
                if replenishment_item is not None
                else 0
            )

            if not is_low_stock and replenishment_quantity == 0:
                continue

            priority = (
                "HIGH"
                if item.available_stock == 0
                else "MEDIUM"
            )

            product_details = [
                DirectorAffectedProduct(
                    marketplace=item.marketplace,
                    sku=item.sku,
                    warehouse_id=item.warehouse_id,
                    physical_stock=item.quantity,
                    reserved_stock=item.reserved_quantity,
                    available_stock=item.available_stock,
                    safety_stock=item.safety_stock,
                    average_daily_demand=(
                        replenishment_item.average_daily_demand
                        if replenishment_item else None
                    ),
                    lead_time_days=(
                        replenishment_item.lead_time_days
                        if replenishment_item else None
                    ),
                    review_period_days=(
                        replenishment_item.review_period_days
                        if replenishment_item else None
                    ),
                    target_stock=(
                        replenishment_item.target_stock
                        if replenishment_item else None
                    ),
                    replenishment_quantity=replenishment_quantity,
                )
            ]

            # Human-readable values used only in recommendation text.
            available_stock_text = format_number(
                item.available_stock
            )

            reserved_stock_text = format_number(
                item.reserved_quantity
            )

            physical_stock_text = format_number(
                item.quantity
            )

            safety_stock_text = format_number(
                item.safety_stock
            )

            average_daily_demand_text = format_number(
                replenishment_item.average_daily_demand
                if replenishment_item else None
            )

            lead_time_text = format_number(
                replenishment_item.lead_time_days
                if replenishment_item else None
            )

            review_period_text = format_number(
                replenishment_item.review_period_days
                if replenishment_item else None
            )

            target_stock_text = format_number(
                replenishment_item.target_stock
                if replenishment_item else None
            )

            replenishment_quantity_text = format_number(
                replenishment_quantity
            )

            if replenishment_quantity > 0:

                title = "Inventory replenishment required"

                description = (
                    f"SKU {item.sku} on {item.marketplace}: "
                    f"{available_stock_text} units available, "
                    f"{reserved_stock_text} reserved, "
                    f"{physical_stock_text} physically in stock. "
                    f"Safety stock: {safety_stock_text} units. "
                    f"Average daily demand: "
                    f"{average_daily_demand_text} units. "
                    f"Lead time: {lead_time_text} days. "
                    f"Review period: {review_period_text} days. "
                    f"Target stock: {target_stock_text} units. "
                    f"Recommended replenishment: "
                    f"{replenishment_quantity_text} units."
                )

                suggested_action = (
                    "Review and approve replenishment of "
                    f"{replenishment_quantity_text} units "
                    f"for SKU {item.sku} on {item.marketplace}."
                )

                rationale = (
                    "The recommendation is based on available stock, "
                    "reserved stock, safety stock, average daily demand, "
                    "lead time and the configured replenishment target."
                )

                management_steps = [
                    (
                        f"Check the current stock of SKU {item.sku} "
                        f"at warehouse {item.warehouse_id}."
                    ),
                    (
                        f"Verify the available quantity of "
                        f"{available_stock_text} units and safety stock "
                        f"of {safety_stock_text} units."
                    ),
                    (
                        f"Review the average daily demand of "
                        f"{average_daily_demand_text} units and lead time "
                        f"of {lead_time_text} days."
                    ),
                    (
                        "Decide whether to approve replenishment "
                        f"of {replenishment_quantity_text} units."
                    ),
                ]

                expected_impact = (
                    "Restoring stock towards the calculated target "
                    "and reducing the risk of stock shortage, subject "
                    "to approval and actual replenishment."
                )

                category = "REPLENISHMENT"

            else:

                title = "Low inventory level detected"

                description = (
                    f"SKU {item.sku} on {item.marketplace}: "
                    f"{available_stock_text} units available, "
                    f"{reserved_stock_text} reserved, "
                    f"{physical_stock_text} physically in stock. "
                    f"Safety stock: {safety_stock_text} units. "
                    f"Average daily demand: "
                    f"{average_daily_demand_text} units. "
                    f"Lead time: {lead_time_text} days. "
                    f"Review period: {review_period_text} days. "
                    f"Target stock: {target_stock_text} units. "
                    f"Recommended replenishment: "
                    f"{replenishment_quantity_text} units."
                )

                suggested_action = (
                    f"Review stock availability for SKU {item.sku} "
                    f"at warehouse {item.warehouse_id} and investigate "
                    "the shortage."
                )

                rationale = (
                    "Available stock is below the configured safety stock."
                )

                management_steps = [
                    (
                        f"Check physical and reserved stock "
                        f"for SKU {item.sku}."
                    ),
                    (
                        f"Verify why available stock "
                        f"({available_stock_text}) is below safety stock "
                        f"({safety_stock_text})."
                    ),
                    (
                        "Review whether replenishment planning is required."
                    ),
                ]

                expected_impact = (
                    "Earlier identification of a potential stock shortage."
                )

                category = "INVENTORY"

            recommendations.append(
                DirectorRecommendation(
                    recommendation_id=(
                        f"{category}-{item.marketplace}-{item.sku}"
                    ),
                    category=category,
                    priority=priority,
                    title=title,
                    description=description,
                    suggested_action=suggested_action,
                    marketplace=item.marketplace,
                    affected_skus=[item.sku],
                    affected_product_details=product_details,
                    management_steps=management_steps,
                    expected_impact=expected_impact,
                    requires_approval=True,
                    rationale=rationale,
                )
            )

        # ---------------------------------------------------------
        # 3. Add SLA recommendations not already covered by risks.
        # ---------------------------------------------------------

        risk_order_ids = {
            risk["order_id"]
            for risk in risks
            if risk["risk_type"] in (
                "OVERDUE_DELIVERY",
                "DELIVERY_DEADLINE_APPROACHING",
            )
        }

        sla_groups = {}

        for order in delivery_orders:

            if order.sla_status not in ("OVERDUE", "AT_RISK"):
                continue

            if order.order_id in risk_order_ids:
                continue

            key = (
                order.sla_status,
                order.marketplace,
            )

            sla_groups.setdefault(key, []).append(order)

        for (sla_status, marketplace), group in sla_groups.items():

            order_ids = sorted({
                item.order_id
                for item in group
            })

            is_overdue = sla_status == "OVERDUE"

            order_details = [
                DirectorAffectedOrder(
                    order_id=item.order_id,
                    marketplace=item.marketplace,
                    order_status=item.order_status,
                    sla_status=item.sla_status,
                    delivery_deadline=item.delivery_deadline,
                    delay_hours=item.delay_hours,
                    hours_until_deadline=item.hours_until_deadline,
                )
                for item in group
            ]

            recommendations.append(
                DirectorRecommendation(
                    recommendation_id=(
                        f"DELIVERY-{marketplace}-{sla_status}"
                    ),
                    category="DELIVERY",
                    priority="HIGH" if is_overdue else "MEDIUM",
                    title=(
                        "Overdue deliveries require intervention"
                        if is_overdue
                        else "Deliveries are at risk"
                    ),
                    description=(
                        f"{len(order_ids)} order(s) on {marketplace} "
                        f"have SLA status {sla_status}. "
                        "See affected order details for deadlines and delays."
                    ),
                    suggested_action=(
                        "Contact the responsible logistics team and "
                        "review the delivery progress."
                    ),
                    marketplace=marketplace,
                    affected_orders=order_ids,
                    affected_order_details=order_details,
                    management_steps=[
                        "Review the affected orders and their SLA details.",
                        "Contact the responsible logistics team.",
                        "Agree on corrective actions and monitor progress.",
                    ],
                    expected_impact=(
                        "Improved control over delivery deadlines "
                        "and timely escalation of SLA problems."
                    ),
                    requires_approval=True,
                    rationale=(
                        f"Detected by DeliverySLAService: {sla_status}."
                    ),
                )
            )

        return recommendations
