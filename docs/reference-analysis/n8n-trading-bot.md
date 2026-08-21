# Reference Architecture Analysis: n8n Trading Bot

**Repository Name**: n8n Trading Bot (jacobfranco / n8n-trading-bot ecosystem)  
**Repository URL**: https://github.com/jacobfranco/n8n-trading-bot  
**License**: MIT License  
**Analysis Date**: August 2026  

---

## 1. Architectural Overview
The n8n Trading Bot ecosystem explores low-code event-driven orchestration where n8n handles external workflow triggers (breaking news RSS feeds, economic calendar releases, scheduled daily reviews) and connects via webhooks to microservices or AI models to dispatch notifications and triggers.

```
External Triggers (RSS, Webhook, Schedule) ──► n8n Workflow Engine
                                                        │
                                                        ├──► News Webhook Ingestion
                                                        ├──► Daily Portfolio Report Webhook
                                                        └──► Notification Channels (Telegram/Discord)
```

## 2. Dependencies
- Node.js / n8n runtime
- Webhook JSON payloads
- REST endpoints

## 3. License & IP Classification
- **License**: MIT
- **Legal Reuse Status**: Excellent workflow automation patterns. Clean-room implementation treats n8n as an optional automation sidecar, keeping all core financial, risk, and consensus logic strictly inside Alpha Trading 305's Python backend.

## 4. Useful Modules & Concepts
- **Webhook-Driven Modularity**: Decoupling trigger schedules and external data ingestion from the core application logic.
- **Visual Workflow Templates**: Providing pre-configured JSON workflow graphs for news scanning and report distribution.

## 5. Dangerous Coupling & Weaknesses
- **Risk of Placing Core Logic in Low-Code**: Attempting to run complex quantitative indicators or order state machines inside n8n nodes causes performance bottlenecks and race conditions.

## 6. What Alpha Trading 305 Implements & Improves
1. **Automation Layer Only**: n8n serves solely as an external orchestrator; core state management, risk calculations, and consensus reside in FastAPI/SQLAlchemy/Redis.
2. **Dedicated Webhook Endpoints**: Clean, authenticated REST webhooks (`/api/v1/webhooks/news`, `/research`, `/daily-report`, `/alert`, `/paper-trading`).
3. **Bundled Workflow Templates**: Ready-to-import JSON workflow files in `workflows/n8n/` for seamless zero-friction user import.
