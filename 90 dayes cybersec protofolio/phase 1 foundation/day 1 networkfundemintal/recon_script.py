import json
import dns.resolver
import subprocess

top_100_subdomains = [
    "www", "mail", "remote", "blog", "webmail", "server", "ns1", "ns2", "smtp", "secure",
    "vpn", "m", "shop", "ftp", "mail2", "test", "portal", "admin", "dev", "support",
    "api", "news", "imap", "pop3", "stats", "dns1", "dns2", "mx1", "mx2", "cloud",
    "app", "help", "login", "pages", "cpanel", "forum", "docs", "media", "stage", "staging",
    "images", "static", "demo", "status", "crm", "owa", "autodiscover", "en", "register", "accounts",
    "billing", "client", "clients", "connect", "download", "files", "internal", "intranet", "jobs", "local",
    "manage", "marketing", "members", "mobile", "monitor", "my", "network", "office", "online", "partner",
    "partners", "payment", "payments", "portfolio", "print", "projects", "promo", "public", "reports", "research",
    "router", "sales", "search", "secure2", "services", "share", "site", "sites", "sms", "source",
    "sql", "staff", "store", "sync", "system", "tools", "track", "tracking", "update", "user",
    "users", "video", "vps", "web", "wiki"
]

results = []

for index, sub in enumerate(top_100_subdomains, start=1):
    target_host = f"{sub}.example.com"
    
    try:
        answers = dns.resolver.resolve(target_host, 'A')#type of dns qerey
        ip_address = answers[0].to_text()
        
        process = subprocess.run(
            ["tracert", "-d", "-4", ip_address],#any options in traceroutes
            capture_output=True,
            text=True
        )
        
        results.append({
            "subdomain": sub,
            "target": target_host,
            "ip": ip_address,
            "traceroute_output": process.stdout
        })
      
  
        
    except Exception as e:
        pass



# Use "a" mode to append a new line to the file
with open("recon_results.jsonl", "a") as f:
    f.write(json.dumps(results) + "\n")

print("done")