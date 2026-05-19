"""
DNS Guardian - DNS Filtering Server
Intercepts DNS queries and filters based on blacklist/whitelist
"""

import socket
import threading
import json
import sqlite3
from datetime import datetime
from dnslib import DNSRecord, DNSHeader, DNSQuestion, RR, A, QTYPE
import requests

class DNSServer:
    def __init__(self, host='127.0.0.1', port=8053, upstream_dns='8.8.8.8'):
        self.host = host
        self.port = port
        self.upstream_dns = upstream_dns
        self.blacklist = self.load_json('blacklist.json')
        self.whitelist = self.load_json('whitelist.json')
        self.rmm_domains = self.get_rmm_domains()
        self.running = False
        self.init_database()
        
    def load_json(self, filename):
        """Load JSON configuration file"""
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
                return data.get('domains', [])
        except FileNotFoundError:
            return []
    
    def reload_lists(self):
        """Reload blacklist and whitelist"""
        self.blacklist = self.load_json('blacklist.json')
        self.whitelist = self.load_json('whitelist.json')
    
    def get_rmm_domains(self):
        """Return list of RMM software domains to block"""
        return [
            # AnyDesk
            'anydesk.com',
            'net.anydesk.com',
            # TeamViewer
            'teamviewer.com',
            'tv.teamviewer.com',
            'dteamviewer.com',
            # RustDesk
            'rustdesk.com',
            'rustdesk.net',
            # ScreenConnect (ConnectWise)
            'screenconnect.com',
            'connectwise.com',
            'control.com'
        ]
    
    def init_database(self):
        """Initialize SQLite database for logs"""
        self.conn = sqlite3.connect('logs.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS dns_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                domain TEXT NOT NULL,
                timestamp DATETIME NOT NULL,
                action TEXT NOT NULL,
                client_ip TEXT NOT NULL
            )
        ''')
        self.conn.commit()
    
    def log_query(self, domain, action, client_ip):
        """Log DNS query to database"""
        timestamp = datetime.now().isoformat()
        try:
            self.cursor.execute(
                'INSERT INTO dns_logs (domain, timestamp, action, client_ip) VALUES (?, ?, ?, ?)',
                (domain, timestamp, action, client_ip)
            )
            self.conn.commit()
        except Exception as e:
            print(f"Error logging query: {e}")
    
    def is_rmm_domain(self, domain):
        """Check if domain is RMM software"""
        domain_lower = domain.lower()
        for rmm_domain in self.rmm_domains:
            if rmm_domain in domain_lower or domain_lower.endswith(rmm_domain):
                return True
        return False
    
    def is_blacklisted(self, domain):
        """Check if domain is in blacklist"""
        domain_lower = domain.lower()
        for blacklisted in self.blacklist:
            if blacklisted in domain_lower or domain_lower.endswith(blacklisted):
                return True
        return False
    
    def is_whitelisted(self, domain):
        """Check if domain is in whitelist"""
        domain_lower = domain.lower()
        for whitelisted in self.whitelist:
            if whitelisted in domain_lower or domain_lower.endswith(whitelisted):
                return True
        return False
    
    def resolve_dns(self, domain):
        """Resolve DNS query using upstream DNS server"""
        try:
            query = DNSRecord.question(domain)
            response = query.send(self.upstream_dns, 53, timeout=2)
            return DNSRecord.parse(response)
        except Exception as e:
            print(f"DNS resolution error: {e}")
            return None
    
    def handle_query(self, data, client_address):
        """Handle incoming DNS query"""
        try:
            request = DNSRecord.parse(data)
            question = request.q
            domain = str(question.qname).rstrip('.')
            qtype = QTYPE[question.qtype]
            client_ip = client_address[0]
            
            print(f"[DNS Query] {domain} from {client_ip}")
            
            # Check for RMM domains first
            if self.is_rmm_domain(domain):
                print(f"[BLOCKED] RMM domain detected: {domain}")
                self.log_query(domain, 'blocked_rmm', client_ip)
                return self.create_blocked_response(request)
            
            # Check blacklist
            if self.is_blacklisted(domain):
                print(f"[BLOCKED] Blacklisted domain: {domain}")
                self.log_query(domain, 'blocked_blacklist', client_ip)
                return self.create_blocked_response(request)
            
            # Check whitelist (if whitelist is not empty, only allow whitelisted domains)
            if self.whitelist and not self.is_whitelisted(domain):
                print(f"[BLOCKED] Not in whitelist: {domain}")
                self.log_query(domain, 'blocked_not_whitelisted', client_ip)
                return self.create_blocked_response(request)
            
            # Resolve normally
            print(f"[ALLOWED] Resolving: {domain}")
            self.log_query(domain, 'allowed', client_ip)
            response = self.resolve_dns(domain)
            
            if response:
                return response
            else:
                return self.create_blocked_response(request)
                
        except Exception as e:
            print(f"Error handling query: {e}")
            return self.create_blocked_response(DNSRecord.parse(data))
    
    def create_blocked_response(self, request):
        """Create DNS response that blocks the domain (returns 0.0.0.0)"""
        reply = DNSRecord(DNSHeader(id=request.header.id, qr=1, aa=1, ra=1), q=request.q)
        reply.add_answer(RR(request.q.qname, QTYPE.A, ttl=300, rdata=A('0.0.0.0')))
        return reply
    
    def start(self):
        """Start DNS server"""
        self.running = True
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.bind((self.host, self.port))
        print(f"[DNS Guardian] Server started on {self.host}:{self.port}")
        print(f"[DNS Guardian] Upstream DNS: {self.upstream_dns}")
        print(f"[DNS Guardian] Blacklisted domains: {len(self.blacklist)}")
        print(f"[DNS Guardian] Whitelisted domains: {len(self.whitelist)}")
        
        while self.running:
            try:
                data, client_address = self.socket.recvfrom(512)
                response = self.handle_query(data, client_address)
                self.socket.sendto(response.pack(), client_address)
            except Exception as e:
                if self.running:
                    print(f"Server error: {e}")
    
    def stop(self):
        """Stop DNS server"""
        self.running = False
        if hasattr(self, 'socket'):
            self.socket.close()
        if hasattr(self, 'conn'):
            self.conn.close()
        print("[DNS Guardian] Server stopped")

if __name__ == '__main__':
    server = DNSServer()
    try:
        server.start()
    except KeyboardInterrupt:
        server.stop()
