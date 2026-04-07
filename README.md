# NEXUS - Intelligent Life OS

Multi-agent AI system built for Google Hack2Skill Hackathon.
Manages tasks, calendar, notes and meetings through coordinated AI agents.

## Live Demo
https://nexus-agent-815051419270.us-central1.run.app/dev-ui

## Video Demo URL
https://drive.google.com/file/d/1HCk99tMWqXbxvh-7D15GBSY31IK4n1NL/view?usp=drive_link

## Architecture
- Orchestrator Agent (Gemini 2.5 Flash via Vertex AI)
- Task Agent - manages to-dos and priorities
- Schedule Agent - manages calendar events
- Notes Agent - manages knowledge base
- Meeting Agent - records meetings and action items

## Tech Stack
- Google ADK 1.14.0
- Gemini 2.5 Flash (Vertex AI)
- Cloud SQL PostgreSQL
- Google Cloud Run

## Try These Prompts
- What are my high priority tasks?
- What events do I have coming up?
- Give me my weekly briefing
- Search my notes for architecture
