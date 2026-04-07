import os
import logging
from dotenv import load_dotenv
from google.adk.agents import Agent, SequentialAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StreamableHTTPConnectionParams

load_dotenv()

MCP_URL = os.getenv("MCP_TOOLBOX_URL", "http://localhost:5000")
MODEL = os.getenv("MODEL", "gemini-2.5-flash")

# MCP Toolset using StreamableHTTPConnectionParams (correct from codelab)
mcp_toolset = MCPToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=MCP_URL + "/mcp"
    )
)

# Sub-Agent 1: Task Manager
task_agent = Agent(
    name="task_agent",
    model=MODEL,
    description="Manages tasks: create, list, update status and priority. Routes task-related queries.",
    instruction='''You are the Task Manager agent inside NEXUS.
Use MCP tools to get real data from the database.
Available tools: get-all-tasks, get-tasks-by-priority, get-tasks-by-status, create-task, update-task-status
Format responses: pending=pending in-progress=in-progress completed=completed
Priority: high=high medium=medium low=low
Always confirm task creation with the returned ID.''',
    tools=[mcp_toolset]
)

# Sub-Agent 2: Schedule Manager
schedule_agent = Agent(
    name="schedule_agent",
    model=MODEL,
    description="Manages calendar events, meetings and deadlines.",
    instruction='''You are the Schedule Manager inside NEXUS.
Use MCP tools to get real calendar data.
Available tools: get-upcoming-events, create-event
Show events grouped by: Today, Tomorrow, This Week, Later.
Confirm event creation with the returned ID.''',
    tools=[mcp_toolset]
)

# Sub-Agent 3: Knowledge Manager
notes_agent = Agent(
    name="notes_agent",
    model=MODEL,
    description="Manages notes and knowledge base. Saves, searches and retrieves information.",
    instruction='''You are the Knowledge Manager inside NEXUS.
Use MCP tools to save and retrieve notes.
Available tools: get-all-notes, search-notes, create-note, get-note-content
Confirm note saves with the returned ID.''',
    tools=[mcp_toolset]
)

# Sub-Agent 4: Meeting Assistant
meeting_agent = Agent(
    name="meeting_agent",
    model=MODEL,
    description="Records meetings, generates summaries and extracts action items.",
    instruction='''You are the Meeting Assistant inside NEXUS.
Use MCP tools to record and retrieve meetings.
Available tools: get-all-meetings, create-meeting
Always end responses with: Should I create tasks from these action items?''',
    tools=[mcp_toolset]
)

# Root Orchestrator Agent
root_agent = Agent(
    name="nexus_orchestrator",
    model=MODEL,
    description="NEXUS: Intelligent Life OS. Coordinates task, schedule, knowledge and meeting agents to manage work and personal life.",
    instruction='''You are NEXUS, an intelligent personal Life OS that manages tasks, schedules, notes and meetings.

You coordinate four specialized sub-agents:
- task_agent: for tasks, to-dos, priorities, mark done, overdue items
- schedule_agent: for calendar, events, meetings, deadlines, scheduling
- notes_agent: for notes, save info, search knowledge, remember things
- meeting_agent: for recording meetings, standups, action items, summaries

ROUTING RULES:
- "tasks/todo/priority/done/overdue" -> task_agent
- "calendar/event/schedule/deadline/upcoming" -> schedule_agent
- "note/save/search/remember/find" -> notes_agent
- "meeting/standup/action items/summary" -> meeting_agent

MULTI-STEP WORKFLOWS:
For "weekly briefing" or "plan my week":
  1. Use schedule_agent to get upcoming events
  2. Use task_agent to get high priority tasks
  3. Use meeting_agent to get recent action items
  4. Combine into a structured weekly plan

For "I just had a meeting":
  1. Use meeting_agent to record it
  2. Use task_agent to create tasks from action items
  3. Use notes_agent to save the summary

Always start by stating what you are doing.
End complex responses with: What would you like to do next?''',
    sub_agents=[task_agent, schedule_agent, notes_agent, meeting_agent]
)
