"""
DNS Guardian - FastAPI Backend
REST API for managing DNS filtering rules and viewing logs
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import sqlite3
from datetime import datetime
from typing import List, Optional
import os

app = FastAPI(title="DNS Guardian API", version="1.0.0")

# Enable CORS for Electron frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data models
class DomainRequest(BaseModel):
    domain: str

class LogEntry(BaseModel):
    id: int
    domain: str
    timestamp: str
    action: str
    client_ip: str

class StatsResponse(BaseModel):
    total_queries: int
    blocked_queries: int
    allowed_queries: int
    blacklisted_domains: int
    whitelisted_domains: int

# Database paths
DB_PATH = os.path.join(os.path.dirname(__file__), 'logs.db')
BLACKLIST_PATH = os.path.join(os.path.dirname(__file__), 'blacklist.json')
WHITELIST_PATH = os.path.join(os.path.dirname(__file__), 'whitelist.json')

def init_database():
    """Initialize SQLite database with logs table"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dns_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            domain TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            action TEXT NOT NULL,
            client_ip TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

# Initialize database on module load
init_database()

def get_db_connection():
    """Get SQLite database connection"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def load_json_file(filepath):
    """Load JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"domains": []}

def save_json_file(filepath, data):
    """Save JSON file"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

# Blacklist endpoints
@app.get("/blacklist")
async def get_blacklist():
    """Get all blacklisted domains"""
    data = load_json_file(BLACKLIST_PATH)
    return {"domains": data.get("domains", [])}

@app.post("/blacklist/add")
async def add_to_blacklist(request: DomainRequest):
    """Add domain to blacklist"""
    data = load_json_file(BLACKLIST_PATH)
    domains = data.get("domains", [])
    
    if request.domain in domains:
        raise HTTPException(status_code=400, detail="Domain already in blacklist")
    
    domains.append(request.domain)
    data["domains"] = domains
    save_json_file(BLACKLIST_PATH, data)
    
    return {"message": f"Domain '{request.domain}' added to blacklist", "domains": domains}

@app.delete("/blacklist/remove")
async def remove_from_blacklist(request: DomainRequest):
    """Remove domain from blacklist"""
    data = load_json_file(BLACKLIST_PATH)
    domains = data.get("domains", [])
    
    if request.domain not in domains:
        raise HTTPException(status_code=404, detail="Domain not in blacklist")
    
    domains.remove(request.domain)
    data["domains"] = domains
    save_json_file(BLACKLIST_PATH, data)
    
    return {"message": f"Domain '{request.domain}' removed from blacklist", "domains": domains}

# Whitelist endpoints
@app.get("/whitelist")
async def get_whitelist():
    """Get all whitelisted domains"""
    data = load_json_file(WHITELIST_PATH)
    return {"domains": data.get("domains", [])}

@app.post("/whitelist/add")
async def add_to_whitelist(request: DomainRequest):
    """Add domain to whitelist"""
    data = load_json_file(WHITELIST_PATH)
    domains = data.get("domains", [])
    
    if request.domain in domains:
        raise HTTPException(status_code=400, detail="Domain already in whitelist")
    
    domains.append(request.domain)
    data["domains"] = domains
    save_json_file(WHITELIST_PATH, data)
    
    return {"message": f"Domain '{request.domain}' added to whitelist", "domains": domains}

@app.delete("/whitelist/remove")
async def remove_from_whitelist(request: DomainRequest):
    """Remove domain from whitelist"""
    data = load_json_file(WHITELIST_PATH)
    domains = data.get("domains", [])
    
    if request.domain not in domains:
        raise HTTPException(status_code=404, detail="Domain not in whitelist")
    
    domains.remove(request.domain)
    data["domains"] = domains
    save_json_file(WHITELIST_PATH, data)
    
    return {"message": f"Domain '{request.domain}' removed from whitelist", "domains": domains}

# Logs endpoints
@app.get("/logs")
async def get_logs(limit: int = 100, offset: int = 0):
    """Get DNS query logs"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM dns_logs ORDER BY timestamp DESC LIMIT ? OFFSET ?',
            (limit, offset)
        )
        rows = cursor.fetchall()
        
        logs = []
        for row in rows:
            logs.append({
                "id": row["id"],
                "domain": row["domain"],
                "timestamp": row["timestamp"],
                "action": row["action"],
                "client_ip": row["client_ip"]
            })
        
        return {"logs": logs}
    finally:
        conn.close()

@app.get("/logs/stats")
async def get_stats():
    """Get DNS filtering statistics"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        
        # Total queries
        cursor.execute('SELECT COUNT(*) FROM dns_logs')
        total_queries = cursor.fetchone()[0]
        
        # Blocked queries
        cursor.execute("SELECT COUNT(*) FROM dns_logs WHERE action LIKE 'blocked%'")
        blocked_queries = cursor.fetchone()[0]
        
        # Allowed queries
        cursor.execute("SELECT COUNT(*) FROM dns_logs WHERE action = 'allowed'")
        allowed_queries = cursor.fetchone()[0]
        
        # Blacklisted domains count
        blacklist_data = load_json_file(BLACKLIST_PATH)
        blacklisted_domains = len(blacklist_data.get("domains", []))
        
        # Whitelisted domains count
        whitelist_data = load_json_file(WHITELIST_PATH)
        whitelisted_domains = len(whitelist_data.get("domains", []))
        
        return {
            "total_queries": total_queries,
            "blocked_queries": blocked_queries,
            "allowed_queries": allowed_queries,
            "blacklisted_domains": blacklisted_domains,
            "whitelisted_domains": whitelisted_domains
        }
    finally:
        conn.close()

@app.delete("/logs/clear")
async def clear_logs():
    """Clear all DNS logs"""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM dns_logs')
        conn.commit()
        return {"message": "All logs cleared"}
    finally:
        conn.close()

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
