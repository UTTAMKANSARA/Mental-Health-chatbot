import re
import json
import time
import os

LOG_DIR = 'logs'
QUEUE_DIR = 'queue'
TRIAGE_FILE = os.path.join(QUEUE_DIR, 'triage.json')
LOG_FILE = os.path.join(LOG_DIR, 'chat_logs.jsonl')

def ensure_dirs():
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(QUEUE_DIR, exist_ok=True)

def redact_pii(text: str) -> str:
    """
    Simple redaction for email and phone numbers.
    """
    # Email
    text = re.sub(r'[\w\.-]+@[\w\.-]+\.\w+', '[REDACTED_EMAIL]', text)
    # Phone (simple generic)
    text = re.sub(r'\b\d{10,12}\b', '[REDACTED_PHONE]', text)
    return text

def log_message(data: dict):
    ensure_dirs()
    # Deep copy to avoid mutating original for response
    log_entry = json.loads(json.dumps(data))
    
    # Redact
    if 'text' in log_entry:
        log_entry['text'] = redact_pii(log_entry['text'])
    if 'response' in log_entry:
        log_entry['response'] = redact_pii(log_entry['response'])
        
    log_entry['timestamp'] = time.time()
    
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(log_entry) + '\n')

def push_to_triage(data: dict):
    ensure_dirs()
    triage_entry = json.loads(json.dumps(data))
    triage_entry['timestamp'] = time.time()
    triage_entry['status'] = 'open'
    triage_entry['notes'] = []
    
    current_queue = get_triage_queue()
    current_queue.append(triage_entry)
    
    _save_queue(current_queue)

def get_triage_queue():
    if not os.path.exists(TRIAGE_FILE):
        return []
    try:
        with open(TRIAGE_FILE, 'r') as f:
            content = f.read()
            if not content: return []
            return json.loads(content)
    except json.JSONDecodeError:
        return []

def resolve_triage_item(index: int):
    queue = get_triage_queue()
    if 0 <= index < len(queue):
        queue.pop(index)
        _save_queue(queue)
        return True
    return False

def add_triage_note(index: int, note: str):
    queue = get_triage_queue()
    if 0 <= index < len(queue):
        if 'notes' not in queue[index]:
            queue[index]['notes'] = []
        queue[index]['notes'].append({
            'note': note,
            'timestamp': time.time(),
            'author': 'clinician'
        })
        _save_queue(queue)
        return True
    return False

def _save_queue(queue):
    ensure_dirs()
    with open(TRIAGE_FILE, 'w') as f:
        json.dump(queue, f, indent=2)
