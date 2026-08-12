# Day 1/90: Network Fundamentals & DNS

**Roadmap Progress:** 1 / 90  
**Focus:** OSI vs. TCP/IP Models, Encapsulation, ICMP, DNS Architecture, and Core Reconnaissance Tools (`ping`, `traceroute`, `whois`, `dig`).

---
## 1. Practice Environment & Rooms Played

* **TryHackMe - Intro to Networking:** [https://tryhackme.com/room/introtonetworking](https://tryhackme.com/room/introtonetworking)
* **TryHackMe - DNS in Detail:** [https://tryhackme.com/room/dnsindetail](https://tryhackme.com/room/dnsindetail)
* **Supplementary Reading:** [Cloudflare - What is DNS?](https://www.cloudflare.com/learning/dns/what-is-dns/)

---

## 2. The OSI Model: Deep Breakdown & Pentester Context

The OSI model is a legacy 7-layer theoretical framework. Even though modern networks run on TCP/IP, OSI is essential because it gives you the exact mental model of how computer communication works under the hood.
+---------------------------------------------------+
|  7. Application   (User/Program Network Interface)|
|  6. Presentation  (Standardization & Encryption)  |
|  5. Session       (Connection & Talk Tracking)    |
|  4. Transport     (TCP/UDP - Data Transport)      |
|  3. Network       (IP Addressing & ICMP Routing)  |
|  2. Data Link     (MAC Address & Frame Checks)    |
|  1. Physical      (Raw Bits & Electrical Pulses)  |
+---------------------------------------------------+

### Layer-by-Layer Breakdown

#### Layer 7 — Application
* **What it does:** The direct interaction layer between software applications and network capabilities. It provides the interface for apps to send and receive data.
* **Pentester Context:** This is where web application vulnerabilities live (SQL Injection, XSS, Command Injection, LFI/RFI).

#### Layer 6 — Presentation
* **What it does:** Translates application-specific data into a standardized format that receiving systems can understand. Handles encoding, data compression, and encryption/decryption (e.g., converting web/app data into hex or cipher text).
* **Key Feature:** Standardizes formatting across different platforms (e.g., WhatsApp vs. Facebook app traffic). Handles SSL/TLS operations.

#### Layer 5 — Session
* **What it does:** Manages how systems open, maintain, and terminate communication channels. It synchronizes communication and handles session uniqueness.
* **Key Feature:** Prevents traffic cross-contamination. This is why you can open 10 tabs in a single browser simultaneously without your data streams getting mixed up.

#### Layer 4 — Transport
* **What it does:** The actual "truck" that carries your data. It breaks traffic down into bite-sized chunks (**segments** for TCP, **datagrams** for UDP) and selects the transmission protocol.
* **Protocol Split:**
  * **TCP (Transmission Control Protocol):** Connection-based. Favors accuracy/reliability over raw speed (file transfers, SSH, web browsing). Tracks packets and re-sends lost data.
  * **UDP (User Datagram Protocol):** Connectionless ("fire and forget"). Favors speed over reliability (Skype/VoIP, video streaming, quick DNS queries). If packets drop, it doesn't care.

#### Layer 3 — Network
* **What it does:** Handles logical addressing (IPv4/IPv6) and router-to-router path determination across networks.
* **Pentester Context:** **One of the most critical layers in cybersecurity.** Core protocols like IP and ICMP live here. This layer is where network scanning, IP routing analysis, and header manipulation take place.

#### Layer 2 — Data Link
* **What it does:** Handles physical addressing on the local network using unique **MAC addresses** burnt into the Network Interface Card (NIC) at the factory.
* **Key Feature:** Determines exact local device delivery (e.g., making sure a frame goes to PC2 instead of PC1 or PC3 on the same switch). Uses **ARP** to resolve IP addresses to MACs. Converts packets into frames, checks for transmission errors, and prepares data for bit conversion.
* **Local Check:** View your MAC details using `ipconfig /all` (Windows) or `ip a` / `ifconfig` (Linux). Can be spoofed in software despite being factory-set.

#### Layer 1 — Physical
* **What it does:** Converts binary data (1s and 0s) into physical electrical pulses, radio waves, or optical signals across hardware media.
* **Note for the 90-Day Plan:** Involves signal modulation and carrier frequencies—we won't need to dive deep into physical layer physics for this roadmap.

---

## 3. Data Encapsulation & De-Encapsulation

Each OSI layer adds its own header (containing layer-specific metadata) to the data payload as it moves down the stack.
[Application Data]                         -> Layer 7-5 Data
[TCP Header] + [Data]                      -> Layer 4 Segment
[IP Header] + [TCP Header] + [Data]        -> Layer 3 Packet
[MAC Header] + [IP Header] + [TCP] + [Data] -> Layer 2 Frame
10110100101100101...                       -> Layer 1 Bits
* **Encapsulation (Sender):** Top to Bottom — Data gets wrapped with layer-specific headers at every step.
* **De-Encapsulation (Receiver):** Bottom to Top — Receiver strips off headers layer-by-layer until pure application data reaches Layer 7.

---

## 4. TCP/IP Model & The 3-Way Handshake

While OSI is theoretical, **TCP/IP** is the actual functional suite of the Internet. Some modern models break TCP/IP into 5 layers by splitting the Network Interface layer into Data Link and Physical (matching OSI layers 1 & 2). Both the 4-layer (RFC 1122) and 5-layer views are valid.

### The TCP 3-Way Handshake

TCP establishes connection state before sending data payload:
Client                               Server
|                                    |
| ------------ SYN ----------------> |  (Synchronize request)
| <---------- SYN-ACK -------------- |  (Acknowledge SYN + Send Server SYN)
| ------------ ACK ----------------> |  (Acknowledge Server SYN)
|                                    |
| ====== Connection Established ==== |

**Offensive Note:** Manipulating or intentionally dropping parts of the handshake (e.g., SYN Flooding, or Nmap SYN Stealth Scanning `-sS`) allows pentesters to scan open ports without completing a full, logged TCP connection.

---

## 5. ICMP & Diagnostic Recon Tools

### ICMP (Internet Control Message Protocol)
* **Purpose:** Handles network connectivity diagnostics and device reachability reports. Uses **Echo Request** (Type 8) and **Echo Reply** (Type 0).
* **Why Pentesters Love ICMP:** It is highly flexible. Pentesters can modify header properties, edit code fields, and craft custom ICMP payloads (e.g., using Python libraries like `scapy` or custom ping scripts) to perform host discovery or build covert data channels.

### Tool Implementations

* **`ping`:** Uses ICMP Echo requests to test if a target is alive and measure round-trip time.
* **`traceroute` (Linux) / `tracert` (Windows):** The "big brother" heavy-traffic tool. Maps out the full hop-by-hop router path from your machine to the destination by manipulating IP packet TTL (Time To Live) values.

---

## 6. Domain Name System (DNS) & Information Gathering

Domains act as human-friendly aliases for IP addresses.

### Local Resolution Precedence
When you request a domain name, your OS checks resolution paths in this order:
1. **Local `hosts` File:** Local static mappings (`/etc/hosts` on Linux, `C:\Windows\System32\drivers\etc\hosts` on Windows). **Always takes precedence!**
2. **Local DNS Cache:** Recent resolution results saved in memory.
3. **Recursive Resolver:** ISP or public DNS server (e.g., Google `8.8.8.8`, Cloudflare `1.1.1.1`).

### The DNS Resolution Chain
[Client Request]
|
v
[Recursive Resolver]
|
+---> 1. [Root Name Server] (.) ---------> Returns TLD Server IP
|
+---> 2. [TLD Name Server] (.com) ------> Returns Authoritative Server IP
|
+---> 3. [Authoritative Name Server] ---> Returns Final Target IP Address
## 7. Recon Tool Command Cheat Sheet

### `whois`
Queries domain registrars to retrieve domain registration metadata, contact info (if not redacted by GDPR), creation/expiration dates, and authoritative name servers.

```bash
whois tryhackme.com
dig (Domain Information Groper)
Manually queries recursive or authoritative DNS servers for explicit record types (A, AAAA, NS, MX, TXT).

# Query A record (IP address)
dig targetdomain.com A

# Query Nameservers
dig targetdomain.com NS

# Query Mail Exchange records via specific DNS server (e.g., Google 8.8.8.8)
dig @8.8.8.8 targetdomain.com MX
CommandCategoryCore Purposeping <target>Host DiscoverySends ICMP Echo requests to test host reachabilitytraceroute <target>Path MappingTraces packet hop count and router paths via TTL manipulationwhois <domain>Domain ReconRetrieves registrar registration and nameserver recordsdig <domain> <type>DNS InspectionDirectly queries specific DNS record typesipconfig / ifconfigLocal InterfaceDisplays interface details, local IP, and MAC addresses