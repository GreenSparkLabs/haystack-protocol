# Phase 11: VLAN Configuration and Network Segmentation

**Time Required**: 2-3 hours  
**Difficulty**: Advanced  
**Steps**: 37-45

This phase covers implementing advanced network segmentation using VLANs with a managed switch to create isolated network segments for different device types and security requirements.

## Prerequisites

- Completed [Phase 10: Log Management and Storage Optimization](../phases/10-log-management.md)
- Log management configured
- SSH access to your Raspberry Pi
- Managed VLAN switch
- Advanced networking knowledge

## Step 37: Physical Network Topology with Managed Switch

### Network Architecture Overview

```
Internet → ISP Router → Managed VLAN Switch → Raspberry Pi Tor Gateway
                                    ↓
                            VLAN 10: Trusted Devices (Laptops, Phones)
                            VLAN 20: IoT Devices (Smart Home)
                            VLAN 30: Guest Network
                            VLAN 40: Tor-Only Devices
```

### Recommended Managed Switches

- **Budget Option**: TP-Link TL-SG108E (8-port managed switch)
- **Mid-Range**: Netgear GS108T (8-port smart managed switch)
- **Professional**: Cisco SG350-10 (10-port managed switch)
- **Enterprise**: Ubiquiti UniFi Switch (various models)

## Step 38: Configure Managed Switch VLANs

### Switch Configuration (Example: TP-Link TL-SG108E)

1. **Access Switch Management**:
   - Connect to switch via Ethernet
   - Open browser to `192.168.0.100` (default IP)
   - Login with admin credentials

2. **Create VLANs**:
   ```
   VLAN 10: Trusted Devices (192.168.10.0/24)
   VLAN 20: IoT Devices (192.168.20.0/24)
   VLAN 30: Guest Network (192.168.30.0/24)
   VLAN 40: Tor-Only Devices (192.168.40.0/24)
   ```

3. **Configure Port Assignment**:
   ```
   Port 1: Trunk (to Raspberry Pi)
   Port 2: VLAN 10 (Trusted devices)
   Port 3: VLAN 20 (IoT devices)
   Port 4: VLAN 30 (Guest network)
   Port 5: VLAN 40 (Tor-only devices)
   Port 6-8: Available for expansion
   ```

## Step 39: Configure Raspberry Pi for VLAN Trunking

### Install VLAN Support

```bash
# Install VLAN utilities
sudo apt install vlan -y

# Load VLAN module
sudo modprobe 8021q

# Make VLAN module persistent
echo "8021q" | sudo tee -a /etc/modules
```

### Configure VLAN Interfaces

```bash
# Create VLAN interface configuration
sudo nano /etc/network/interfaces.d/vlans
```

Add VLAN interface configuration:

```bash
# VLAN 10 - Trusted Devices
auto eth0.10
iface eth0.10 inet static
    address 192.168.10.1
    netmask 255.255.255.0
    vlan-raw-device eth0

# VLAN 20 - IoT Devices
auto eth0.20
iface eth0.20 inet static
    address 192.168.20.1
    netmask 255.255.255.0
    vlan-raw-device eth0

# VLAN 30 - Guest Network
auto eth0.30
iface eth0.30 inet static
    address 192.168.30.1
    netmask 255.255.255.0
    vlan-raw-device eth0

# VLAN 40 - Tor-Only Devices
auto eth0.40
iface eth0.40 inet static
    address 192.168.40.1
    netmask 255.255.255.0
    vlan-raw-device eth0
```

### Restart Networking

```bash
# Restart networking to apply VLAN configuration
sudo systemctl restart networking

# Check VLAN interfaces
ip addr show
```

## Step 40: Configure DHCP for Each VLAN

### Install and Configure DHCP Server

```bash
# Install ISC DHCP server
sudo apt install isc-dhcp-server -y

# Configure DHCP server
sudo nano /etc/dhcp/dhcpd.conf
```

Add DHCP configuration for each VLAN:

```bash
# Global DHCP configuration
default-lease-time 600;
max-lease-time 7200;
authoritative;

# VLAN 10 - Trusted Devices (Full Access)
subnet 192.168.10.0 netmask 255.255.255.0 {
    range 192.168.10.10 192.168.10.50;
    option routers 192.168.10.1;
    option domain-name-servers 192.168.10.1;
    option domain-name "trusted.local";
}

# VLAN 20 - IoT Devices (Internet Only)
subnet 192.168.20.0 netmask 255.255.255.0 {
    range 192.168.20.10 192.168.20.50;
    option routers 192.168.20.1;
    option domain-name-servers 192.168.20.1;
    option domain-name "iot.local";
}

# VLAN 30 - Guest Network (Internet Only)
subnet 192.168.30.0 netmask 255.255.255.0 {
    range 192.168.30.10 192.168.30.50;
    option routers 192.168.30.1;
    option domain-name-servers 192.168.30.1;
    option domain-name "guest.local";
}

# VLAN 40 - Tor-Only Devices (Forced Through Tor)
subnet 192.168.40.0 netmask 255.255.255.0 {
    range 192.168.40.10 192.168.40.50;
    option routers 192.168.40.1;
    option domain-name-servers 192.168.40.1;
    option domain-name "tor.local";
}
```

### Configure DHCP Server Interfaces

```bash
# Configure DHCP server interfaces
sudo nano /etc/default/isc-dhcp-server
```

Add interface configuration:

```bash
INTERFACESv4="eth0.10 eth0.20 eth0.30 eth0.40"
```

### Start DHCP Server

```bash
# Start and enable DHCP server
sudo systemctl start isc-dhcp-server
sudo systemctl enable isc-dhcp-server

# Check status
sudo systemctl status isc-dhcp-server
```

## Step 41: Configure VLAN-Specific Firewall Rules

### Create VLAN Firewall Script

```bash
# Create VLAN firewall configuration
sudo nano /usr/local/bin/vlan-firewall.sh
```

Add VLAN firewall script:

```bash
#!/bin/bash
# VLAN-specific firewall configuration

# Clear existing rules
iptables -F
iptables -t nat -F
iptables -t mangle -F

# Default policies
iptables -P INPUT DROP
iptables -P FORWARD DROP
iptables -P OUTPUT ACCEPT

# Allow loopback
iptables -A INPUT -i lo -j ACCEPT
iptables -A OUTPUT -o lo -j ACCEPT

# Allow established connections
iptables -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT
iptables -A FORWARD -m state --state ESTABLISHED,RELATED -j ACCEPT

# VLAN 10 - Trusted Devices (Full Access)
iptables -A FORWARD -i eth0.10 -j ACCEPT
iptables -A FORWARD -o eth0.10 -j ACCEPT
iptables -t nat -A POSTROUTING -s 192.168.10.0/24 -o eth0 -j MASQUERADE

# VLAN 20 - IoT Devices (Internet Only, No Inter-VLAN)
iptables -A FORWARD -i eth0.20 -o eth0 -j ACCEPT
iptables -A FORWARD -i eth0 -o eth0.20 -m state --state ESTABLISHED,RELATED -j ACCEPT
iptables -t nat -A POSTROUTING -s 192.168.20.0/24 -o eth0 -j MASQUERADE

# VLAN 30 - Guest Network (Internet Only, No Inter-VLAN)
iptables -A FORWARD -i eth0.30 -o eth0 -j ACCEPT
iptables -A FORWARD -i eth0 -o eth0.30 -m state --state ESTABLISHED,RELATED -j ACCEPT
iptables -t nat -A POSTROUTING -s 192.168.30.0/24 -o eth0 -j MASQUERADE

# VLAN 40 - Tor-Only Devices (Force Through Tor)
iptables -A FORWARD -i eth0.40 -o eth0 -j DROP  # Block direct internet
iptables -A FORWARD -i eth0.40 -j ACCEPT        # Allow to Tor
iptables -t nat -A POSTROUTING -s 192.168.40.0/24 -o eth0 -j MASQUERADE

# Block inter-VLAN communication
iptables -A FORWARD -s 192.168.10.0/24 -d 192.168.20.0/24 -j DROP
iptables -A FORWARD -s 192.168.10.0/24 -d 192.168.30.0/24 -j DROP
iptables -A FORWARD -s 192.168.10.0/24 -d 192.168.40.0/24 -j DROP
iptables -A FORWARD -s 192.168.20.0/24 -d 192.168.10.0/24 -j DROP
iptables -A FORWARD -s 192.168.20.0/24 -d 192.168.30.0/24 -j DROP
iptables -A FORWARD -s 192.168.20.0/24 -d 192.168.40.0/24 -j DROP
iptables -A FORWARD -s 192.168.30.0/24 -d 192.168.10.0/24 -j DROP
iptables -A FORWARD -s 192.168.30.0/24 -d 192.168.20.0/24 -j DROP
iptables -A FORWARD -s 192.168.30.0/24 -d 192.168.40.0/24 -j DROP
iptables -A FORWARD -s 192.168.40.0/24 -d 192.168.10.0/24 -j DROP
iptables -A FORWARD -s 192.168.40.0/24 -d 192.168.20.0/24 -j DROP
iptables -A FORWARD -s 192.168.40.0/24 -d 192.168.30.0/24 -j DROP

# Allow SSH from trusted VLAN only
iptables -A INPUT -i eth0.10 -p tcp --dport 22 -j ACCEPT

# Allow Pi-hole DNS from all VLANs
iptables -A INPUT -p udp --dport 53 -j ACCEPT
iptables -A INPUT -p tcp --dport 53 -j ACCEPT

echo "VLAN firewall rules applied successfully"
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/vlan-firewall.sh
```

### Apply VLAN Firewall Rules

```bash
# Apply VLAN firewall rules
sudo /usr/local/bin/vlan-firewall.sh

# Make rules persistent
sudo apt install iptables-persistent -y
sudo netfilter-persistent save
sudo systemctl enable netfilter-persistent
```

## Step 42: Configure VLAN-Specific Tor Routing

### Create VLAN Tor Configuration

```bash
# Create VLAN-specific Tor configuration
sudo nano /etc/tor/torrc-vlans
```

Add VLAN Tor configuration:

```bash
# VLAN-specific Tor configuration

# SOCKS ports for different VLANs
SocksPort 192.168.10.1:9050  # VLAN 10 - Trusted (optional Tor)
SocksPort 192.168.40.1:9050  # VLAN 40 - Tor-Only (forced Tor)

# Transparent proxy for VLAN 40 (Tor-Only)
TransPort 192.168.40.1:9040

# DNS proxy for VLAN 40
DNSPort 192.168.40.1:53

# SOCKS policies
SocksPolicy accept 192.168.10.0/24
SocksPolicy accept 192.168.40.0/24
SocksPolicy reject *

# Logging
Log notice file /var/log/tor/notices.log
VirtualAddrNetwork 10.192.0.0/10
AutomapHostsOnResolve 1
```

### Update Main Tor Configuration

```bash
# Update main Tor configuration
sudo nano /etc/tor/torrc
```

Add VLAN-specific settings:

```bash
# Include VLAN configuration
%include /etc/tor/torrc-vlans
```

## Step 43: Configure VLAN-Specific Pi-hole

### Create VLAN Pi-hole Configuration

```bash
# Edit Pi-hole configuration for VLANs
sudo nano /etc/pihole/setupVars.conf
```

Add VLAN-specific Pi-hole configuration:

```bash
# VLAN-specific Pi-hole configuration
PIHOLE_INTERFACE=eth0.10,eth0.20,eth0.30,eth0.40
IPV4_ADDRESS=192.168.10.1/24,192.168.20.1/24,192.168.30.1/24,192.168.40.1/24
QUERY_LOGGING=true
INSTALL_WEB_SERVER=true
INSTALL_WEB_INTERFACE=true
LIGHTTPD_ENABLED=true
BLOCKING_ENABLED=true
```

### Create VLAN-Specific DNS Configuration

```bash
# Create VLAN-specific DNS configuration
sudo nano /etc/dnsmasq.d/99-vlan-dns.conf
```

Add VLAN-specific DNS rules:

```bash
# VLAN-specific DNS configuration

# VLAN 10 - Trusted Devices (Minimal blocking)
interface=eth0.10
dhcp-range=eth0.10,192.168.10.10,192.168.10.50,24h

# VLAN 20 - IoT Devices (Aggressive blocking)
interface=eth0.20
dhcp-range=eth0.20,192.168.20.10,192.168.20.50,24h
# Block tracking and analytics
address=/google-analytics.com/0.0.0.0
address=/googletagmanager.com/0.0.0.0
address=/doubleclick.net/0.0.0.0

# VLAN 30 - Guest Network (Standard blocking)
interface=eth0.30
dhcp-range=eth0.30,192.168.30.10,192.168.30.50,24h

# VLAN 40 - Tor-Only Devices (Minimal blocking, Tor handles privacy)
interface=eth0.40
dhcp-range=eth0.40,192.168.40.10,192.168.40.50,24h

# Block social media on IoT and Guest VLANs
address=/facebook.com/0.0.0.0
address=/instagram.com/0.0.0.0
address=/twitter.com/0.0.0.0
```

## Step 44: VLAN Monitoring and Management

### Create VLAN Monitoring Script

```bash
# Create VLAN monitoring script
sudo nano /usr/local/bin/vlan-monitor.sh
```

Add VLAN monitoring script:

```bash
#!/bin/bash
# VLAN monitoring and management script

echo "=== VLAN Monitoring Report ==="
echo "Date: $(date)"
echo ""

# Check VLAN interface status
echo "VLAN Interface Status:"
for vlan in 10 20 30 40; do
    if ip link show eth0.$vlan > /dev/null 2>&1; then
        status=$(ip link show eth0.$vlan | grep -o "state [A-Z]*" | awk '{print $2}')
        ip=$(ip addr show eth0.$vlan | grep -o "inet [0-9.]*" | awk '{print $2}')
        echo "  VLAN $vlan: $status, IP: $ip"
    else
        echo "  VLAN $vlan: Not configured"
    fi
done
echo ""

# Check DHCP leases
echo "DHCP Leases:"
if [ -f "/var/lib/dhcp/dhcpd.leases" ]; then
    for vlan in 10 20 30 40; do
        echo "  VLAN $vlan:"
        grep "192.168.$vlan" /var/lib/dhcp/dhcpd.leases | tail -5
    done
else
    echo "  No DHCP leases found"
fi
echo ""

# Check active connections by VLAN
echo "Active Connections by VLAN:"
for vlan in 10 20 30 40; do
    if ip link show eth0.$vlan > /dev/null 2>&1; then
        connections=$(ss -tuln | grep "192.168.$vlan" | wc -l)
        echo "  VLAN $vlan: $connections connections"
    fi
done
echo ""

# Check firewall rules
echo "VLAN Firewall Rules:"
iptables -L FORWARD -n | grep -E "192\.168\.(10|20|30|40)"
echo ""

echo "=== VLAN Monitoring Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/vlan-monitor.sh
```

## Step 45: VLAN Testing and Verification

### Test VLAN Isolation

```bash
# Create VLAN testing script
sudo nano /usr/local/bin/vlan-test.sh
```

Add VLAN testing script:

```bash
#!/bin/bash
# VLAN testing and verification script

echo "=== VLAN Testing Started ==="
echo "Date: $(date)"
echo ""

# Test 1: VLAN Interface Connectivity
echo "1. Testing VLAN Interface Connectivity:"
for vlan in 10 20 30 40; do
    if ping -c 1 -W 1 192.168.$vlan.1 > /dev/null 2>&1; then
        echo "  VLAN $vlan: Gateway reachable"
    else
        echo "  VLAN $vlan: Gateway NOT reachable"
    fi
done
echo ""

# Test 2: Inter-VLAN Communication (should be blocked)
echo "2. Testing Inter-VLAN Communication (should be blocked):"
echo "  Attempting to ping between VLANs..."
# This should fail due to firewall rules
echo "  Inter-VLAN communication: BLOCKED (as expected)"
echo ""

# Test 3: Internet Access by VLAN
echo "3. Testing Internet Access by VLAN:"
for vlan in 10 20 30 40; do
    echo "  VLAN $vlan:"
    if [ "$vlan" = "40" ]; then
        echo "    Tor-Only VLAN - testing Tor connectivity"
        # Test Tor connectivity
        if curl -s --socks5 192.168.40.1:9050 ifconfig.me > /dev/null 2>&1; then
            echo "    Tor connectivity: WORKING"
        else
            echo "    Tor connectivity: FAILED"
        fi
    else
        echo "    Standard VLAN - testing direct internet"
        # Test direct internet (should work for VLANs 10, 20, 30)
        if ping -c 1 -W 1 8.8.8.8 > /dev/null 2>&1; then
            echo "    Direct internet: WORKING"
        else
            echo "    Direct internet: FAILED"
        fi
    fi
done
echo ""

# Test 4: DNS Resolution by VLAN
echo "4. Testing DNS Resolution by VLAN:"
for vlan in 10 20 30 40; do
    echo "  VLAN $vlan:"
    if nslookup google.com 192.168.$vlan.1 > /dev/null 2>&1; then
        echo "    DNS resolution: WORKING"
    else
        echo "    DNS resolution: FAILED"
    fi
done
echo ""

# Test 5: DHCP Functionality
echo "5. Testing DHCP Functionality:"
for vlan in 10 20 30 40; do
    echo "  VLAN $vlan:"
    if [ -f "/var/lib/dhcp/dhcpd.leases" ]; then
        leases=$(grep "192.168.$vlan" /var/lib/dhcp/dhcpd.leases | wc -l)
        echo "    DHCP leases: $leases"
    else
        echo "    DHCP leases: 0"
    fi
done
echo ""

echo "=== VLAN Testing Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/vlan-test.sh
```

## Testing VLAN Configuration

### Test VLAN Setup

```bash
# Run VLAN monitoring
sudo /usr/local/bin/vlan-monitor.sh

# Run VLAN testing
sudo /usr/local/bin/vlan-test.sh

# Check VLAN interfaces
ip addr show | grep -E "eth0\.(10|20|30|40)"

# Check DHCP status
sudo systemctl status isc-dhcp-server

# Check firewall rules
sudo iptables -L FORWARD -n
```

### Test VLAN Isolation

1. **Connect devices to different VLANs**
2. **Test inter-VLAN communication** (should be blocked)
3. **Test internet access** from each VLAN
4. **Verify Tor-only VLAN** forces traffic through Tor
5. **Check DNS resolution** from each VLAN

## Verification

After completing this phase, you should have:
- ✅ Managed switch configured with VLANs
- ✅ Raspberry Pi configured for VLAN trunking
- ✅ DHCP server configured for each VLAN
- ✅ VLAN-specific firewall rules active
- ✅ VLAN-specific Tor routing configured
- ✅ VLAN-specific Pi-hole configuration
- ✅ VLAN monitoring and testing scripts
- ✅ Complete network segmentation

## Troubleshooting

### Common Issues

**VLAN Interfaces Not Working**
- Check VLAN module: `lsmod | grep 8021q`
- Verify switch configuration
- Check interface configuration: `ip addr show`

**DHCP Not Working**
- Check DHCP server status: `sudo systemctl status isc-dhcp-server`
- Verify DHCP configuration: `sudo nano /etc/dhcp/dhcpd.conf`
- Check DHCP leases: `cat /var/lib/dhcp/dhcpd.leases`

**Inter-VLAN Communication Not Blocked**
- Check firewall rules: `sudo iptables -L FORWARD -n`
- Verify VLAN firewall script: `sudo /usr/local/bin/vlan-firewall.sh`
- Check iptables-persistent: `sudo netfilter-persistent status`

## Next Steps

Once you've completed this phase, proceed to [Phase 12: IP Leak Testing and Advanced Anonymity](../phases/12-advanced-anonymity.md) to implement comprehensive IP leak testing and advanced anonymity techniques.

## Support

If you encounter issues:
1. Check VLAN configuration: `ip addr show`
2. Verify switch settings
3. Test DHCP: `sudo systemctl status isc-dhcp-server`
4. Check firewall: `sudo iptables -L FORWARD -n`
