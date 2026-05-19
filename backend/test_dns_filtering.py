"""
DNS Guardian - Test Script for DNS Filtering
Tests blacklist/whitelist logic without running DNS server
"""

import json

def load_json(filename):
    """Load JSON file"""
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
            return data.get('domains', [])
    except FileNotFoundError:
        return []

def get_rmm_domains():
    """Return list of RMM software domains to block"""
    return [
        'anydesk.com',
        'net.anydesk.com',
        'teamviewer.com',
        'tv.teamviewer.com',
        'dteamviewer.com',
        'rustdesk.com',
        'rustdesk.net',
        'screenconnect.com',
        'connectwise.com',
        'control.com'
    ]

def is_rmm_domain(domain):
    """Check if domain is RMM software"""
    domain_lower = domain.lower()
    for rmm_domain in get_rmm_domains():
        if rmm_domain in domain_lower or domain_lower.endswith(rmm_domain):
            return True
    return False

def is_blacklisted(domain, blacklist):
    """Check if domain is in blacklist"""
    domain_lower = domain.lower()
    for blacklisted in blacklist:
        if blacklisted in domain_lower or domain_lower.endswith(blacklisted):
            return True
    return False

def is_whitelisted(domain, whitelist):
    """Check if domain is in whitelist"""
    domain_lower = domain.lower()
    for whitelisted in whitelist:
        if whitelisted in domain_lower or domain_lower.endswith(whitelisted):
            return True
    return False

def check_domain(domain, blacklist, whitelist):
    """Check if domain should be blocked or allowed"""
    # Check for RMM domains first
    if is_rmm_domain(domain):
        return 'BLOCKED (RMM Detection)', '0.0.0.0'
    
    # Check blacklist
    if is_blacklisted(domain, blacklist):
        return 'BLOCKED (Blacklist)', '0.0.0.0'
    
    # Check whitelist (if whitelist is not empty, only allow whitelisted domains)
    if whitelist and not is_whitelisted(domain, whitelist):
        return 'BLOCKED (Not in Whitelist)', '0.0.0.0'
    
    # Allow
    return 'ALLOWED', 'Resolved normally'

def main():
    print("=" * 60)
    print("DNS Guardian - DNS Filtering Test")
    print("=" * 60)
    
    # Load lists
    blacklist = load_json('blacklist.json')
    whitelist = load_json('whitelist.json')
    
    print(f"\nBlacklisted domains: {len(blacklist)}")
    print(f"Whitelisted domains: {len(whitelist)}")
    print(f"\nBlacklist: {blacklist}")
    print(f"Whitelist: {whitelist}")
    
    print("\n" + "=" * 60)
    print("Testing DNS Filtering")
    print("=" * 60)
    
    # Test domains
    test_domains = [
        'github.com',           # In blacklist
        'google.com',           # In whitelist
        'microsoft.com',        # In whitelist
        'malware-example.com',  # In blacklist
        'anydesk.com',          # RMM
        'teamviewer.com',       # RMM
        'facebook.com',         # Not in lists
        'unknown-domain.com'    # Not in lists
    ]
    
    print("\n{:<30} {:<25} {:<15}".format("Domain", "Action", "Result"))
    print("-" * 70)
    
    for domain in test_domains:
        action, result = check_domain(domain, blacklist, whitelist)
        print("{:<30} {:<25} {:<15}".format(domain, action, result))
    
    print("\n" + "=" * 60)
    print("Interactive Test Mode")
    print("=" * 60)
    print("Enter domains to test (or 'quit' to exit)")
    
    while True:
        domain = input("\nDomain: ").strip()
        if domain.lower() == 'quit':
            break
        
        if not domain:
            continue
        
        action, result = check_domain(domain, blacklist, whitelist)
        print(f"  Action: {action}")
        print(f"  Result: {result}")

if __name__ == '__main__':
    main()
