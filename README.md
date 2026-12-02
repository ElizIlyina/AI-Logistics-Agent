AI Logistics Director

AI-Powered Logistics Intelligence & Decision Support Platform

Intelligent logistics operations. Predictive insights. Human-controlled decisions.

AI Logistics Director is an AI-powered logistics management and decision-support platform designed to help e-commerce businesses monitor operations, identify risks, analyze demand, manage inventory, and make better-informed logistics decisions across Ozon and Wildberries.

The platform brings operational data, analytics, risk monitoring, and actionable recommendations together in a unified dashboard.

It is designed around one key principle: AI should improve operational decision-making while keeping people in control of critical business decisions.

1. Product Overview

E-commerce logistics operations involve multiple interconnected processes: order management, inventory planning, demand forecasting, warehouse operations, replenishment, and delivery performance.

When these processes are managed separately, businesses may struggle to identify operational risks early, understand the impact of changing demand, and prioritize corrective actions.

AI Logistics Director addresses this challenge through a centralized intelligence layer that combines logistics monitoring, analytical services, risk detection, and AI-assisted recommendations.

Key Objectives

Provide a unified view of logistics operations.

Improve visibility into inventory, orders, warehouses, and deliveries.

Support demand forecasting and replenishment planning.

Identify operational risks and potential delivery issues.

Generate prioritized recommendations.

Support informed decisions through a human-in-the-loop workflow.

2. Core Capabilities

Module

Description

AI Director

Centralized operational overview, decision support, and prioritized recommendations.

Demand Forecasting

Analyzes historical sales data to support demand planning.

Risk Detection

Identifies operational risks requiring attention.

Inventory Management

Provides visibility into inventory levels across marketplaces.

Order Management

Supports order monitoring and lifecycle management.

Replenishment

Supports inventory replenishment planning.

Warehouse Management

Provides warehouse-related operational insights.

Delivery SLA Monitoring

Helps monitor delivery performance and potential SLA risks.

AI Assistant

Provides an interface for interacting with the logistics assistant.

Sales Analytics

Supports analysis of sales history and marketplace performance.

AI Director: Decision Support

The AI Director is the central operational intelligence layer.

It brings together information from different logistics modules and presents:

Overall operational status.

Key performance and operational indicators.

Detected risks.

Prioritized recommendations.

Decision status and available actions.

Recommendations are designed to support operational teams rather than replace them.

Human-in-the-Loop Decision Model

The platform uses a human-approval approach for operational recommendations.

Decision flow:

Operational data is collected from available application data sources.

Relevant services analyze operational conditions.

Risks and potential issues are identified.

Recommendations are generated and prioritized.

A human operator reviews the proposed action.

The operator makes or approves the final decision.

This approach supports transparency, accountability, and controlled decision-making.

3. System Architecture

The platform follows a modular architecture with a React-based frontend and a Python backend.

AI Logistics Director
│
├── Frontend
│   ├── React
│   ├── TypeScript
│   ├── Vite
│   └── Recharts
│
├── Backend
│   ├── FastAPI Application
│   │
│   ├── API Layer
│   │   ├── AI Director
│   │   ├── Assistant
│   │   ├── Orders
│   │   ├── Inventory
│   │   ├── Forecasting
│   │   ├── Replenishment
│   │   ├── Risk Detection
│   │   ├── Sales Analytics
│   │   ├── Warehouse
│   │   └── Delivery
│   │
│   ├── Business Logic
│   │   ├── AI Director Service
│   │   ├── Forecast Service
│   │   ├── Inventory Service
│   │   ├── Order Services
│   │   ├── Replenishment Service
│   │   ├── Risk Detection Service
│   │   ├── Warehouse Service
│   │   └── Delivery SLA Service
│   │
│   └── Data Adapters
│       ├── Ozon Adapter
│       ├── Wildberries Adapter
│       ├── Inventory Adapter
│       └── Sales History Adapter
│
├── Mock Data
│   ├── Orders
│   ├── Inventory
│   ├── Sales History
│   └── AI Director Decisions
│
└── Automated Tests
    └── Backend Test Suite

Architectural Principles

Modularity: Business capabilities are separated into independent services and API modules.

Separation of concerns: The frontend handles presentation and user interaction, while the backend manages application logic and data processing.

Scalability: The modular structure supports future integration of additional marketplaces and logistics services.

Transparency: Recommendations are presented for human review.

Testability: Backend services and API endpoints are covered by automated tests.

4. Technology Stack

Backend

Python

FastAPI

Pydantic

Uvicorn

Google Gen AI SDK

Frontend

React

TypeScript

Vite

Recharts

Lucide React

CSS

Development and Quality Assurance

Pytest

HTTPX

Git

JSON-based demonstration datasets

5. Repository Structure

AI-Logistics-Agent/
│
├── backend/
│   ├── app/
│   │   ├── adapters/
│   │   ├── api/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   │
│   ├── tests/
│   └── requirements.txt
│
├── dashboard/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── pages/
│   │   ├── App.tsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.tsx
│   │
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.ts
│
├── mock-data/
│   ├── ai_director_decisions.json
│   ├── order_lifecycle_state.json
│   ├── ozon_inventory.json
│   ├── ozon_orders.json
│   ├── ozon_sales.json
│   ├── wb_inventory.json
│   ├── wb_orders.json
│   ├── wb_sales.json
│   └── sales_history.json
│
├── test-cases/
│   ├── ai_director_test_cases.md
│   ├── demand_forecasting_test_cases.md
│   ├── delivery_sla_test_cases.md
│   ├── order_management_test_cases.md
│   ├── replenishment_test_cases.md
│   └── warehouse_test_cases.md
│
├── .gitignore
└── README.md

6. Getting Started

Prerequisites

Install the following tools before running the application:

Python 3.11 or later

Node.js and npm

Git

The project has been tested with Python 3.13 and Node.js/npm in the development environment.

6.1 Clone the Repository

git clone https://github.com/ElizIlyina/AI-Logistics-Agent.git
cd AI-Logistics-Agent

6.2 Backend Setup

Create and activate a Python virtual environment.

Windows CMD:

python -m venv backend\.venv
backend\.venv\Scripts\activate

Install dependencies:

pip install -r backend\requirements.txt

Start the FastAPI application from the repository root:

python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

The backend will be available at:

API root: http://127.0.0.1:8000/

Swagger documentation: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/api/v1/health

6.3 Frontend Setup

Open a second terminal window:

cd dashboard
npm ci
npm run dev

Vite will display the local frontend address in the terminal.

The development configuration forwards /api requests to:

http://127.0.0.1:8000

Make sure the backend is running before using the dashboard.

6.4 Production Build

To validate and build the frontend:

cd dashboard
npm run build

The generated production files are placed in:

dashboard/dist/

7. Testing and Quality Assurance

Automated tests are an important part of the development process.

The backend test suite covers API endpoints, business services, data adapters, order lifecycle operations, inventory management, forecasting, replenishment, risk detection, and warehouse functionality.

Run Backend Tests

From the repository root:

backend\.venv\Scripts\python.exe -m pytest backend\tests -q

Current Verification Results

Validation

Result

Backend automated tests

225 passed

Frontend TypeScript compilation

Passed

Frontend production build

Passed

Vite production bundling

Passed

Latest verified backend test result: 225 passed in 7.24 seconds.

These results reflect the development environment at the time of the latest verification.

8. Demonstration Data and Integration Status

The current demonstration environment uses synthetic datasets representing Ozon and Wildberries logistics operations.

The repository includes sample datasets for:

Marketplace orders.

Inventory levels.

Sales history.

Order lifecycle states.

AI Director decisions.

Important: The included datasets are fictional demonstration data. They do not represent actual marketplace transactions or real customer information.

The presence of marketplace adapters in the codebase does not, by itself, mean that live production synchronization with Ozon or Wildberries is enabled.

Live marketplace integration, authentication, and production data synchronization must be configured and verified separately.

This distinction ensures that the demonstration environment remains transparent and reproducible.

9. Security and Responsible Automation

AI Logistics Director is designed with controlled operational decision-making in mind.

Key principles include:

No API credentials or secrets should be committed to the repository.

Environment variables should be used for sensitive configuration.

Demonstration datasets should contain synthetic information.

Critical operational recommendations should remain subject to human review.

Production integrations should use appropriate authentication and access controls.

The project includes a .gitignore configuration to exclude environment files, virtual environments, generated builds, caches, and other local development artifacts.

10. Current Development Status

The project has an implemented backend, a React dashboard, operational modules, demonstration datasets, and an automated backend test suite.

Implemented

Modular FastAPI backend.

React and TypeScript dashboard.

AI Director operational overview.

Decision and recommendation workflow.

Demand forecasting module.

Inventory and order management.

Risk detection.

Replenishment functionality.

Warehouse operations.

Delivery SLA monitoring.

Sales analytics.

AI Assistant API module.

Synthetic marketplace demonstration datasets.

Automated backend tests.

Further Development Opportunities

Verified live Ozon and Wildberries API integrations.

Production authentication and role-based access control.

Persistent production data storage and deployment configuration.

Expanded forecasting evaluation and model monitoring.

Advanced recommendation explainability.

More comprehensive operational KPI monitoring.

Production observability, logging, and alerting.

Multi-tenant support for different businesses.

The development roadmap prioritizes reliable data integration, measurable business value, operational transparency, and scalable deployment.

11. Business Value

AI Logistics Director is intended to help logistics and e-commerce teams move from fragmented operational monitoring toward coordinated, data-informed decision-making.

Potential business value includes:

Earlier visibility into operational risks.

Better-informed inventory planning.

Improved demand planning processes.

More structured replenishment decisions.

Greater visibility into delivery performance.

Reduced manual effort in reviewing operational indicators.

Clearer prioritization of actions for logistics teams.

The platform is designed for e-commerce businesses, marketplace sellers, operations managers, supply chain teams, and logistics decision-makers.

12. Vision

The long-term vision is to evolve AI Logistics Director into an intelligent logistics operations platform that connects marketplace data, predictive analytics, operational workflows, and AI-assisted decision-making.

Rather than treating forecasting, inventory, delivery, and risk management as isolated activities, the platform aims to provide a unified operational intelligence layer.

From logistics monitoring to intelligent logistics management.

13. Project Information

Project: AI Logistics Director
Repository: AI-Logistics-Agent
Category: AI / Logistics / Supply Chain / Decision Support
Marketplaces: Ozon and Wildberries
Application type: Web-based operational dashboard and backend API
Development stage: Working prototype / demonstration environment
Decision model: Human-in-the-loop

Developed as an AI-powered logistics decision-support project for the Create AI Agents Championship 2026.

AI Logistics Director — Turning logistics data into actionable decisions.