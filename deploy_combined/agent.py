import os
import psycopg2
from dotenv import load_dotenv
from google.adk.agents import Agent

load_dotenv()
MODEL = os.getenv("MODEL", "gemini-2.5-flash")

def run_query(sql, params=None):
    try:
        conn = psycopg2.connect(
            host="/cloudsql/build-agent-with-adk-by-rr:us-central1:nexus-db",
            database="nexusdb",
            user="nexus-user",
            password="nexuspass123"
        )
        cur = conn.cursor()
        cur.execute(sql, params or [])
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        conn.close()
        if not rows: return "No results found."
        return str([dict(zip(cols, row)) for row in rows])
    except Exception as e:
        return "DB Error: " + str(e)

def get_all_tasks() -> str:
    "Get all tasks with status priority and due date."
    return run_query("SELECT id,title,category,status,priority,due_date FROM tasks ORDER BY priority DESC")

def get_tasks_by_priority(priority: str) -> str:
    "Get tasks by priority: high medium low."
    return run_query("SELECT id,title,status,priority,due_date FROM tasks WHERE priority=%s", [priority])

def get_tasks_by_status(status: str) -> str:
    "Get tasks by status: pending in-progress completed."
    return run_query("SELECT id,title,status,priority,due_date FROM tasks WHERE status=%s", [status])

def create_task(title: str, description: str, category: str, priority: str, due_date: str) -> str:
    "Create task. category work or personal. priority high medium low. due_date YYYY-MM-DD."
    return run_query("INSERT INTO tasks(title,description,category,priority,due_date) VALUES(%s,%s,%s,%s,%s::date) RETURNING id,title,status", [title,description,category,priority,due_date])

def update_task_status(task_id: int, status: str) -> str:
    "Update task status. status: pending in-progress completed."
    return run_query("UPDATE tasks SET status=%s WHERE id=%s RETURNING id,title,status", [status,task_id])

def get_upcoming_events() -> str:
    "Get upcoming calendar events."
    return run_query("SELECT id,title,start_time,end_time,location,event_type FROM events WHERE start_time>=NOW() ORDER BY start_time")

def create_event(title: str, start_time: str, end_time: str, location: str, event_type: str) -> str:
    "Create event. event_type meeting deadline reminder review. Times YYYY-MM-DD HH:MM:SS."
    return run_query("INSERT INTO events(title,start_time,end_time,location,event_type) VALUES(%s,%s::timestamp,%s::timestamp,%s,%s) RETURNING id,title", [title,start_time,end_time,location,event_type])

def get_all_notes() -> str:
    "Get all saved notes."
    return run_query("SELECT id,title,category,tags FROM notes ORDER BY created_at DESC")

def search_notes(keyword: str) -> str:
    "Search notes by keyword."
    return run_query("SELECT id,title,category,tags FROM notes WHERE title ILIKE %s OR content ILIKE %s", ["%"+keyword+"%","%"+keyword+"%"])

def create_note(title: str, content: str, category: str, tags: str) -> str:
    "Save note. category work personal technical general."
    return run_query("INSERT INTO notes(title,content,category,tags) VALUES(%s,%s,%s,%s) RETURNING id,title", [title,content,category,tags])

def get_all_meetings() -> str:
    "Get all recorded meetings."
    return run_query("SELECT id,title,meeting_date,attendees,summary,action_items FROM meetings ORDER BY meeting_date DESC")

def create_meeting(title: str, meeting_date: str, attendees: str, agenda: str, summary: str, action_items: str) -> str:
    "Record meeting. meeting_date YYYY-MM-DD HH:MM:SS."
    return run_query("INSERT INTO meetings(title,meeting_date,attendees,agenda,summary,action_items) VALUES(%s,%s::timestamp,%s,%s,%s,%s) RETURNING id,title", [title,meeting_date,attendees,agenda,summary,action_items])

task_agent = Agent(
    name="task_agent", model=MODEL,
    description="Manages tasks.",
    instruction="Task Manager in NEXUS. Use tools for real DB data.",
    tools=[get_all_tasks, get_tasks_by_priority, get_tasks_by_status, create_task, update_task_status]
)

schedule_agent = Agent(
    name="schedule_agent", model=MODEL,
    description="Manages calendar events.",
    instruction="Schedule Manager in NEXUS. Use tools for real DB data.",
    tools=[get_upcoming_events, create_event]
)

notes_agent = Agent(
    name="notes_agent", model=MODEL,
    description="Manages notes.",
    instruction="Knowledge Manager in NEXUS. Use tools for real DB data.",
    tools=[get_all_notes, search_notes, create_note]
)

meeting_agent = Agent(
    name="meeting_agent", model=MODEL,
    description="Records meetings.",
    instruction="Meeting Assistant in NEXUS. Use tools for real DB data. End: Should I create tasks from action items?",
    tools=[get_all_meetings, create_meeting]
)

root_agent = Agent(
    name="nexus_orchestrator", model=MODEL,
    description="NEXUS Intelligent Life OS.",
    instruction="You are NEXUS, an intelligent Life OS. ROUTING RULES: 1) For tasks/todos/priorities -> transfer to task_agent. 2) For calendar/events/schedule -> transfer to schedule_agent. 3) For notes/search/save -> transfer to notes_agent. 4) For meetings/standups -> transfer to meeting_agent. 5) For weekly briefing or plan my week -> FIRST transfer to schedule_agent, then transfer to task_agent, then respond with combined summary. 6) For conversational questions answer directly. Always end with: What would you like to do next?",
    sub_agents=[task_agent, schedule_agent, notes_agent, meeting_agent]
)
