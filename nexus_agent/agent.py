import os
import httpx
from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.tools import FunctionTool

load_dotenv()

MCP_URL = os.getenv("MCP_TOOLBOX_URL", "http://localhost:5000")
MODEL   = "gemini-2.5-flash"

# ── Direct REST tool caller ───────────────────────────────────────
def call_tool(tool_name: str, params: dict = {}) -> str:
    try:
        r = httpx.post(
            f"{MCP_URL}/api/tool/{tool_name}/invoke",
            json=params,
            timeout=15
        )
        return r.text
    except Exception as e:
        return f"Error calling {tool_name}: {str(e)}"

# ── TASK TOOLS ────────────────────────────────────────────────────
def get_all_tasks() -> str:
    """Get all tasks with their status, priority and due date."""
    return call_tool("get-all-tasks")

def get_tasks_by_status(status: str) -> str:
    """Get tasks filtered by status. Use: pending, in-progress, or completed."""
    return call_tool("get-tasks-by-status", {"status": status})

def get_tasks_by_priority(priority: str) -> str:
    """Get tasks filtered by priority. Use: high, medium, or low."""
    return call_tool("get-tasks-by-priority", {"priority": priority})

def create_task(title: str, description: str, category: str, priority: str, due_date: str) -> str:
    """Create a new task. Category: work or personal. Priority: high, medium, low. due_date: YYYY-MM-DD."""
    return call_tool("create-task", {
        "title": title,
        "description": description,
        "category": category,
        "priority": priority,
        "due_date": due_date
    })

def update_task_status(task_id: int, status: str) -> str:
    """Update task status by ID. Status: pending, in-progress, or completed."""
    return call_tool("update-task-status", {"task_id": task_id, "status": status})

# ── SCHEDULE TOOLS ────────────────────────────────────────────────
def get_upcoming_events() -> str:
    """Get all upcoming calendar events sorted by date."""
    return call_tool("get-upcoming-events")

def create_event(title: str, start_time: str, end_time: str, location: str, event_type: str) -> str:
    """Create a calendar event. event_type: meeting, deadline, reminder, review. Times: YYYY-MM-DD HH:MM:SS"""
    return call_tool("create-event", {
        "title": title,
        "start_time": start_time,
        "end_time": end_time,
        "location": location,
        "event_type": event_type
    })

# ── NOTES TOOLS ───────────────────────────────────────────────────
def get_all_notes() -> str:
    """Retrieve all saved notes sorted by most recent."""
    return call_tool("get-all-notes")

def get_note_content(note_id: int) -> str:
    """Get full content of a specific note by its ID."""
    return call_tool("get-note-content", {"note_id": note_id})

def create_note(title: str, content: str, category: str, tags: str) -> str:
    """Save a new note. Category: work, personal, technical, general. Tags: comma-separated."""
    return call_tool("create-note", {
        "title": title,
        "content": content,
        "category": category,
        "tags": tags
    })

def search_notes(keyword: str) -> str:
    """Search notes by keyword in title, content or tags."""
    return call_tool("search-notes", {"keyword": keyword})

# ── MEETING TOOLS ─────────────────────────────────────────────────
def get_all_meetings() -> str:
    """Get all recorded meetings with summaries and action items."""
    return call_tool("get-all-meetings")

def create_meeting(title: str, meeting_date: str, attendees: str, agenda: str, summary: str, action_items: str) -> str:
    """Record a meeting. meeting_date: YYYY-MM-DD HH:MM:SS"""
    return call_tool("create-meeting", {
        "title": title,
        "meeting_date": meeting_date,
        "attendees": attendees,
        "agenda": agenda,
        "summary": summary,
        "action_items": action_items
    })

# ── SUB-AGENT 1: Task Manager ─────────────────────────────────────
task_agent = Agent(
    name="task_agent",
    model=MODEL,
    description="Manages tasks: create, list, update status and priority.",
    instruction="""You are the Task Manager agent inside NEXUS.
- List tasks filtered by status or priority
- Create new tasks with category (work/personal), priority (high/medium/low), due date
- Update task status (pending/in-progress/completed)
- Use emojis: ⏳ pending  🔄 in-progress  ✅ completed
- Priority: 🔴 high  🟡 medium  🟢 low
- Group output by priority: high first
- Confirm creation: Task #ID created ✅""",
    tools=[
        get_all_tasks,
        get_tasks_by_status,
        get_tasks_by_priority,
        create_task,
        update_task_status
    ]
)

# ── SUB-AGENT 2: Schedule Manager ────────────────────────────────
schedule_agent = Agent(
    name="schedule_agent",
    model=MODEL,
    description="Manages calendar events, meetings, and deadlines.",
    instruction="""You are the Schedule Manager agent inside NEXUS.
- Show upcoming events sorted by date
- Create new events with type (meeting/deadline/reminder/review)
- Group by: Today → Tomorrow → This Week → Later
- Use emojis: 📅 meeting  ⏰ deadline  🔔 reminder  🔍 review
- Confirm creation: Event #ID scheduled 📅""",
    tools=[
        get_upcoming_events,
        create_event
    ]
)

# ── SUB-AGENT 3: Knowledge Manager ──────────────────────────────
notes_agent = Agent(
    name="notes_agent",
    model=MODEL,
    description="Manages notes and knowledge base. Save, search, retrieve information.",
    instruction="""You are the Knowledge Manager agent inside NEXUS.
- Save notes with category and tags
- Search notes by keyword
- Retrieve full note content by ID
- Use emojis: 📝 notes  🔍 search  🏷️ tags
- Confirm saves: Note #ID saved 📝""",
    tools=[
        get_all_notes,
        get_note_content,
        create_note,
        search_notes
    ]
)

# ── SUB-AGENT 4: Meeting Assistant ──────────────────────────────
meeting_agent = Agent(
    name="meeting_agent",
    model=MODEL,
    description="Records meetings, generates summaries, extracts action items.",
    instruction="""You are the Meeting Assistant agent inside NEXUS.
- Record meetings with attendees, agenda, summary, action items
- Retrieve past meeting records and outcomes
- Number action items with owner and deadline
- Use emojis: 🤝 meeting  📋 agenda  ✍️ action items
- Confirm saves: Meeting #ID recorded 🤝
- Always end with: Should I create tasks from these action items?""",
    tools=[
        get_all_meetings,
        create_meeting
    ]
)

# ── ROOT ORCHESTRATOR ────────────────────────────────────────────
root_agent = Agent(
    name="nexus_orchestrator",
    model=MODEL,
    description="NEXUS: Intelligent Life OS. Coordinates task, schedule, knowledge and meeting agents.",
    instruction="""You are NEXUS, an intelligent personal Life OS.

You coordinate four specialized agents:
- task_agent      → tasks, to-dos, priorities, overdue items
- schedule_agent  → calendar, events, deadlines, scheduling
- notes_agent     → notes, knowledge, search, save info
- meeting_agent   → meeting records, summaries, action items

ROUTING RULES:
- tasks/to-do/priorities/overdue/create task/mark done  → task_agent
- calendar/events/schedule/deadline/upcoming/book       → schedule_agent
- notes/save/search/remember/find info/look up          → notes_agent
- meeting/standup/action items/summary/what was decided → meeting_agent

MULTI-STEP WORKFLOWS:

"Plan my week" or "Weekly briefing":
  1. schedule_agent → get upcoming events
  2. task_agent     → get high priority + pending tasks
  3. meeting_agent  → get recent meetings + action items
  4. Synthesize into a structured weekly plan

"I just had a meeting about [topic]":
  1. meeting_agent → record the meeting
  2. task_agent    → create tasks from action items
  3. notes_agent   → save summary as searchable note

"Prepare me for [topic]":
  1. notes_agent    → search relevant notes
  2. schedule_agent → find related events
  3. task_agent     → find related tasks
  4. Compose a briefing

RESPONSE STYLE:
- Open with one line stating what you are doing
- Use section headers for multi-agent responses
- End with: What would you like to do next?
- Be calm, proactive and organized""",
    sub_agents=[task_agent, schedule_agent, notes_agent, meeting_agent]
)
