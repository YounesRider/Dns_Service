"""
DNS Guardian - Windows Hosts File Manager
Blocks domains by modifying Windows hosts file directly
No DNS server required
"""

import os
import json
from datetime import datetime

HOSTS_PATH = r"C:\Windows\System32\drivers\etc\hosts"

def load_json(filename):
    """Load JSON file"""
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
            return data.get('domains', [])
    except FileNotFoundError:
        return []

def backup_hosts():
    """Backup current hosts file"""
    backup_path = HOSTS_PATH + ".backup"
    if os.path.exists(HOSTS_PATH):
        with open(HOSTS_PATH, 'r') as src, open(backup_path, 'w') as dst:
            dst.write(src.read())
        print(f"Backup created: {backup_path}")
    return backup_path

def read_hosts():
    """Read current hosts file"""
    if not os.path.exists(HOSTS_PATH):
        return []
    
    with open(HOSTS_PATH, 'r') as f:
        lines = f.readlines()
    
    return lines

def write_hosts(lines):
    """Write to hosts file"""
    with open(HOSTS_PATH, 'w') as f:
        f.writelines(lines)
    print("Hosts file updated")

def get_blocked_domains():
    """Get currently blocked domains from hosts file"""
    lines = read_hosts()
    blocked = []
    
    for line in lines:
        line = line.strip()
        if line.startswith('127.0.0.1') or line.startswith('0.0.0.0'):
            parts = line.split()
            if len(parts) >= 2:
                blocked.append(parts[1])
    
    return blocked

def apply_blacklist():
    """Apply blacklist to hosts file"""
    print("=" * 60)
    print("DNS Guardian - Applying Blacklist to Hosts File")
    print("=" * 60)
    
    # Load blacklist
    blacklist = load_json('blacklist.json')
    print(f"\nBlacklisted domains: {len(blacklist)}")
    
    # Backup current hosts
    backup_hosts()
    
    # Read current hosts
    lines = read_hosts()
    
    # Remove DNS Guardian entries
    filtered_lines = []
    for line in lines:
        if '# DNS Guardian' not in line:
            filtered_lines.append(line)
    
    # Add header
    filtered_lines.append("\n# DNS Guardian - Blacklisted Domains\n")
    filtered_lines.append(f"# Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Add blocked domains
    for domain in blacklist:
        filtered_lines.append(f"127.0.0.1 {domain}\n")
    
    # Write back
    write_hosts(filtered_lines)
    
    print(f"\nBlocked {len(blacklist)} domains in hosts file")
    print("\nNOTE: You may need to flush DNS cache:")
    print("  ipconfig /flushdns")

def clear_dns_guardian_entries():
    """Remove DNS Guardian entries from hosts file"""
    print("=" * 60)
    print("DNS Guardian - Removing Entries from Hosts File")
    print("=" * 60)
    
    # Backup current hosts
    backup_hosts()
    
    # Read current hosts
    lines = read_hosts()
    
    # Remove DNS Guardian entries
    filtered_lines = []
    removed_count = 0
    for line in lines:
        if '# DNS Guardian' not in line and not (line.strip().startswith('127.0.0.1') or line.strip().startswith('0.0.0.0')):
            filtered_lines.append(line)
        elif line.strip().startswith('127.0.0.1') or line.strip().startswith('0.0.0.0'):
            removed_count += 1
    
    # Write back
    write_hosts(filtered_lines)
    
    print(f"\nRemoved {removed_count} DNS Guardian entries")
    print("\nNOTE: You may need to flush DNS cache:")
    print("  ipconfig /flushdns")

def show_status():
    """Show current blocking status"""
    print("=" * 60)
    print("DNS Guardian - Current Status")
    print("=" * 60)
    
    blacklist = load_json('blacklist.json')
    whitelist = load_json('whitelist.json')
    blocked = get_blocked_domains()
    
    print(f"\nBlacklist: {len(blacklist)} domains")
    print(f"Whitelist: {len(whitelist)} domains")
    print(f"Currently blocked in hosts: {len(blocked)} domains")
    
    if blocked:
        print("\nBlocked domains:")
        for domain in blocked[:10]:
            print(f"  - {domain}")
        if len(blocked) > 10:
            print(f"  ... and {len(blocked) - 10} more")

def main():
    print("\nDNS Guardian - Hosts File Manager")
    print("=" * 60)
    print("1. Apply blacklist to hosts file")
    print("2. Remove DNS Guardian entries from hosts")
    print("3. Show current status")
    print("4. Exit")
    
    choice = input("\nSelect option (1-4): ").strip()
    
    if choice == '1':
        apply_blacklist()
    elif choice == '2':
        clear_dns_guardian_entries()
    elif choice == '3':
        show_status()
    elif choice == '4':
        print("Exiting...")
    else:
        print("Invalid option")

if __name__ == '__main__':
    # Check if running as administrator
    try:
        import ctypes
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
        if not is_admin:
            print("ERROR: This script requires administrator privileges")
            print("Please run as administrator")
            input("Press Enter to exit...")
            exit(1)
    except:
        print("WARNING: Could not verify administrator privileges")
    
    main()
