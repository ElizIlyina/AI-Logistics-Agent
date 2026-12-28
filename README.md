AI Logistics Director

AI-Powered Logistics Intelligence & Decision Support Platform

Intelligent logistics operations. Predictive insights. Human-controlled decisions.






## Live Application

| Component | Status | Link |
|---|---|---|
| Production Dashboard | Deployed | [Open Dashboard](https://ai-logistics-agent-xi.vercel.app) |
| Backend API | Deployed | [Open API](https://ai-logistics-agent-xez4.onrender.com) |
| Swagger Documentation | Available | [API Docs](https://ai-logistics-agent-xez4.onrender.com/docs) |
| Source Code | Public | [GitHub](https://github.com/ElizIlyina/AI-Logistics-Agent) |

Deployment architecture: React frontend hosted on Vercel and FastAPI backend hosted on Render.

1. Project Overview

AI Logistics Director is an AI-powered logistics management and decision-support platform designed to help e-commerce businesses monitor operations, identify risks, analyze demand, manage inventory, and make better-informed logistics decisions across Ozon and Wildberries.

The platform brings operational data, analytics, risk monitoring, and actionable recommendations together in a unified dashboard.

Its central principle is simple:

AI should improve operational decision-making while keeping people in control of critical business decisions.

The project addresses interconnected logistics processes, including order management, inventory planning, demand forecasting, warehouse operations, replenishment, and delivery performance.

2. The Problem

E-commerce logistics operations involve multiple interconnected processes. When these processes are managed separately, teams may face challenges such as:

Limited visibility across orders, inventory, warehouses, and deliveries.

Difficulty identifying operational risks early.

Challenges understanding changing demand and inventory pressure.

Time-consuming manual review of operational indicators.

Difficulty prioritizing corrective actions across different workflows.

AI Logistics Director addresses these challenges through a centralized operational intelligence layer.

3. Core Capabilities

Module

Description

AI Director

Centralized operational overview, decision support, and prioritized recommendations

Demand Forecasting

Analysis of historical sales data to support demand planning

Risk Detection

Identification of operational risks requiring attention

Inventory Management

Visibility into inventory levels across marketplaces

Order Management

Order monitoring and lifecycle management

Replenishment

Inventory replenishment planning

Warehouse Management

Warehouse-related operational insights

Delivery SLA Monitoring

Delivery performance monitoring and potential SLA risks

AI Assistant

Interface for interacting with the logistics assistant

Sales Analytics

Analysis of sales history and marketplace performance

Human-in-the-Loop Decision Model

The platform uses a human-approval approach for operational recommendations.

Operational data is collected from available application data sources.

Relevant services analyze operational conditions.

Risks and potential issues are identified.

Recommendations are generated and prioritized.

A human operator reviews the proposed action.

The operator makes or approves the final decision.

The platform is designed to support transparency, accountability, and controlled decision-making rather than unrestricted autonomous execution.

4. System Architecture

The platform follows a modular architecture with a React-based frontend and a Python backend.

Frontend

React

TypeScript

Vite

Recharts

Lucide React

Backend

Python

FastAPI

Pydantic

Uvicorn

Google Gen AI SDK

Backend API Modules

AI Director

Assistant

Orders

Inventory

Forecasting

Replenishment

Risk Detection

Sales Analytics

Warehouse

Delivery

Business Logic

The backend separates business functionality into dedicated services, including:

AI Director Service

Forecast Service

Inventory Service

Order Services

Replenishment Service

Risk Detection Service

Warehouse Service

Delivery SLA Service

Data Adapters

The project includes adapters for marketplace and operational data sources, including Ozon, Wildberries, inventory, and sales history.

The existence of adapters does not imply that live marketplace synchronization is currently enabled.

Cloud Deployment

Layer

Technology

Deployment

Frontend

React, TypeScript, Vite

Vercel

Backend

Python, FastAPI, Uvicorn

Render

API routing

Vercel rewrites

Production

Source control

Git

GitHub

The frontend forwards /api/* requests to the deployed FastAPI backend through Vercel rewrites.

5. Technology Stack

Backend: Python, FastAPI, Pydantic, Uvicorn, Google Gen AI SDK.

Frontend: React, TypeScript, Vite, Recharts, Lucide React, CSS.

Quality Assurance: Pytest, HTTPX, automated backend tests.

Deployment and Development: Git, GitHub, Render, Vercel, JSON-based demonstration datasets.

6. Repository Structure

AI-Logistics-Agent/
│
├── backend/
│   ├── app/
│   │   ├── adapters/
│   │   ├── api/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── main.py
│   ├── tests/
│   └── requirements.txt
│
├── dashboard/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── pages/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.ts
│   └── vercel.json
│
├── mock-data/
├── test-cases/
├── .gitignore
└── README.md

7. Getting Started

Prerequisites

Python 3.13

Node.js and npm

Git

Clone the Repository

git clone https://github.com/ElizIlyina/AI-Logistics-Agent.git
cd AI-Logistics-Agent

Backend Setup

Create and activate a virtual environment.

Windows CMD:

python -m venv backend\.venv
backend\.venv\Scripts\activate

Install dependencies:

pip install -r backend\requirements.txt

Start the backend from the repository root:

python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

Local backend endpoints:

API root: http://127.0.0.1:8000/

Swagger documentation: http://127.0.0.1:8000/docs

Health check: http://127.0.0.1:8000/api/v1/health

Frontend Setup

Open a second terminal:

cd dashboard
npm ci
npm run dev

Vite displays the local frontend address in the terminal.

The development configuration forwards /api requests to the local backend at http://127.0.0.1:8000.

Production Build

cd dashboard
npm run build

The generated production files are placed in dashboard/dist/.

8. Testing and Quality Assurance

The backend test suite covers API endpoints, business services, data adapters, order lifecycle operations, inventory management, forecasting, replenishment, risk detection, and warehouse functionality.

Latest Verified Results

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

Render backend deployment

Live

Backend health check

Healthy

Vercel frontend deployment

Production

Run backend tests from the repository root:

backend\.venv\Scripts\python.exe -m pytest backend\tests -q

The test result reflects the latest verified development environment and should not be interpreted as a guarantee of production performance.

9. Demonstration Data and Integration Status

The current public demonstration environment uses synthetic datasets representing Ozon and Wildberries logistics operations.

Included demonstration datasets cover:

Marketplace orders.

Inventory levels.

Sales history.

Order lifecycle states.

AI Director decisions.

Important: The included datasets are fictional demonstration data. They do not represent actual marketplace transactions or real customer information.

Live marketplace integration, authentication, and production data synchronization have not been verified as part of this public demo. The presence of marketplace adapters in the codebase does not mean that live production synchronization is enabled.

This distinction keeps the demonstration transparent and reproducible.

10. Security and Responsible Automation

AI Logistics Director follows controlled operational decision-making principles:

API credentials and secrets should not be committed to the repository.

Environment variables should be used for sensitive configuration.

Demonstration datasets should contain synthetic information.

Critical operational recommendations should remain subject to human review.

Production integrations should use appropriate authentication and access controls.

The project includes .gitignore rules to exclude environment files, virtual environments, generated builds, caches, and other local development artifacts.

11. Current Development Status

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

Public cloud deployment of frontend and backend.

Further Development Opportunities

Verified live Ozon and Wildberries API integrations.

Production authentication and role-based access control.

Persistent production data storage.

Expanded forecasting evaluation and model monitoring.

Advanced recommendation explainability.

More comprehensive operational KPI monitoring.

Production observability, logging, and alerting.

Multi-tenant support for different businesses.

12. Business Value

AI Logistics Director is intended to help logistics and e-commerce teams move from fragmented operational monitoring toward coordinated, data-informed decision-making.

Potential business value includes:

Earlier visibility into operational risks.

Better-informed inventory planning.

Improved demand planning processes.

More structured replenishment decisions.

Greater visibility into delivery performance.

Reduced manual effort in reviewing operational indicators.

Clearer prioritization of actions for logistics teams.

These are intended business outcomes, not yet independently measured results. Their impact should be validated through real operational integrations and customer pilots.

13. Product Vision

The long-term vision is to develop AI Logistics Director into an intelligent logistics decision-support platform that connects marketplace operations, forecasting, inventory planning, warehouse processes, and delivery performance.

Future development will focus on:

Reliable marketplace integrations.

More advanced predictive analytics.

Explainable AI recommendations.

Secure enterprise workflows.

Measurable operational performance improvements.

Scalable support for multiple businesses and marketplaces.

The platform is built around a consistent principle:

AI provides intelligence. People retain control.

Project Links

Live Dashboard: https://ai-logistics-agent-xi.vercel.app

Backend API: https://ai-logistics-agent-xez4.onrender.com

Swagger Documentation: https://ai-logistics-agent-xez4.onrender.com/docs

Health Check: https://ai-logistics-agent-xez4.onrender.com/api/v1/health

GitHub Repository: https://github.com/ElizIlyina/AI-Logistics-Agent

AI Logistics Director — AI-assisted logistics intelligence and human-controlled decision support for e-commerce operations.