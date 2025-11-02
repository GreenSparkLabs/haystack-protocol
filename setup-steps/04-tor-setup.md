# Phase 4: Tor Proxy and Anonymity Setup

**Time Required**: 1-2 hours  
**Difficulty**: Intermediate  
**Steps**: 9-11

This phase covers installing and configuring Tor to create a network-wide anonymity solution that routes all traffic through the Tor network.

## Prerequisites

- Completed [Phase 3: VPN Server Setup](../phases/03-vpn-setup.md)
- PiVPN and WireGuard configured
- SSH access to your Raspberry Pi
- Understanding of Tor network basics

## Step 9: Install and Configure Tor

```bash
# Install Tor
sudo apt install tor -y

# Configure Tor
sudo nano /etc/tor/torrc
```

Add the following configuration:

```bash
# Tor proxy configuration
SocksPort 192.168.1.100:9050
SocksPolicy accept 192.168.1.0/24
RunAsDaemon 1
DataDirectory /var/lib/tor
Log notice file /var/log/tor/notices.log
VirtualAddrNetwork 10.192.0.0/10
AutomapHostsOnResolve 1
TransPort 9040
DNSPort 53
```

### Tor Configuration Explained

- **`SocksPort 192.168.1.100:9050`**: SOCKS proxy on your Pi's IP
- **`SocksPolicy accept 192.168.1.0/24`**: Allow connections from your local network
- **`TransPort 9040`**: Transparent proxy port for iptables redirection
- **`DNSPort 53`**: DNS proxy for anonymous DNS resolution
- **`VirtualAddrNetwork 10.192.0.0/10`**: Virtual network for .onion addresses

## Step 10: Configure iptables for Tor Routing

```bash
# Create iptables script
sudo nano /etc/iptables-tor.sh
```

Add the following script:

```bash
#!/bin/bash
# Tor routing iptables rules

# Clear existing rules
iptables -F
iptables -t nat -F

# Allow loopback
iptables -A INPUT -i lo -j ACCEPT
iptables -A OUTPUT -o lo -j ACCEPT

# Allow established connections
iptables -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT

# Allow Tor traffic
iptables -A OUTPUT -m owner --uid-owner debian-tor -j ACCEPT
iptables -A OUTPUT -j REJECT

# Redirect traffic through Tor
iptables -t nat -A OUTPUT -m owner --uid-owner debian-tor -j RETURN
iptables -t nat -A OUTPUT -p tcp --syn -j REDIRECT --to-ports 9040
iptables -t nat -A OUTPUT -p udp --dport 53 -j REDIRECT --to-ports 53
iptables -t nat -A OUTPUT -p tcp --dport 53 -j REDIRECT --to-ports 53
```

Make it executable and run:

```bash
sudo chmod +x /etc/iptables-tor.sh
sudo /etc/iptables-tor.sh
```

### Make iptables Rules Persistent

```bash
# Install iptables-persistent
sudo apt install iptables-persistent -y

# Save current rules
sudo netfilter-persistent save

# Enable automatic loading
sudo systemctl enable netfilter-persistent
```

## Step 11: Set Up WiFi Access Point with Tor Routing

```bash
# Install required packages
sudo apt install hostapd dnsmasq -y

# Configure hostapd
sudo nano /etc/hostapd/hostapd.conf
```

Add access point configuration:

```bash
interface=wlan0
driver=nl80211
ssid=OnionRouter
hw_mode=g
channel=7
wmm_enabled=0
macaddr_acl=0
auth_algs=1
ignore_broadcast_ssid=0
wpa=2
wpa_passphrase=SecurePassword123
wpa_key_mgmt=WPA-PSK
wpa_pairwise=TKIP
rsn_pairwise=CCMP
```

Configure dnsmasq:

```bash
sudo nano /etc/dnsmasq.conf
```

Add:

```bash
interface=wlan0
dhcp-range=192.168.4.2,192.168.4.20,255.255.255.0,24h
```

### Configure Network Interfaces

```bash
# Configure wlan0 interface
sudo nano /etc/dhcpcd.conf
```

Add WiFi interface configuration:

```bash
# WiFi interface for access point
interface wlan0
static ip_address=192.168.4.1/24
nohook wpa_supplicant
```

### Enable Services

```bash
# Enable and start services
sudo systemctl enable hostapd
sudo systemctl enable dnsmasq
sudo systemctl start hostapd
sudo systemctl start dnsmasq

# Restart networking
sudo systemctl restart dhcpcd
```

## Advanced Tor Configuration

### Enhanced Security Settings

```bash
# Edit Tor configuration for enhanced security
sudo nano /etc/tor/torrc
```

Add security enhancements:

```bash
# Enhanced security settings
SafeLogging 1
DisableDebuggerAttachment 1
EnforceDistinctSubnets 1
StrictNodes 0
ExitNodes {us},{ca},{gb}
ExcludeNodes {cn},{ru},{ir},{sy},{kp}
```

### Tor Circuit Management

```bash
# Create Tor circuit management script
sudo nano /usr/local/bin/tor-circuit-manager.sh
```

Add circuit management script:

```bash
#!/bin/bash
# Tor circuit management script

echo "Current Tor circuit information:"
sudo -u debian-tor tor --list-fingerprint

echo ""
echo "Forcing new circuit..."
echo "SIGNAL NEWNYM" | sudo nc -U /var/run/tor/control

echo "New circuit established"
sudo -u debian-tor tor --list-fingerprint
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/tor-circuit-manager.sh
```

## Testing Tor Configuration

### Test Tor Proxy

```bash
# Test Tor SOCKS proxy
curl --socks5 192.168.1.100:9050 ifconfig.me

# Test Tor DNS
nslookup google.com 192.168.1.100

# Check Tor status
sudo systemctl status tor
```

### Test WiFi Access Point

1. **Connect to "OnionRouter" WiFi network**
2. **Use password**: SecurePassword123
3. **Test internet access** - should route through Tor
4. **Check IP address** - should show Tor exit node

### Verify Tor Routing

```bash
# Check if traffic is routed through Tor
sudo netstat -tulpn | grep -E ":9050|:9040|:53"

# Monitor Tor connections
sudo journalctl -u tor -f

# Check Tor circuit
sudo -u debian-tor tor --list-fingerprint
```

## Client Configuration

### Configure Devices to Use Tor

#### Windows
1. **Proxy Settings**:
   - Go to Settings > Network & Internet > Proxy
   - Enable "Use a proxy server"
   - Address: 192.168.1.100, Port: 9050
   - Type: SOCKS5

#### macOS
1. **System Preferences**:
   - Go to Network > Advanced > Proxies
   - Check "SOCKS Proxy"
   - Server: 192.168.1.100, Port: 9050

#### Linux
```bash
# Set environment variables
export http_proxy=socks5://192.168.1.100:9050
export https_proxy=socks5://192.168.1.100:9050

# Or configure in browser
# Firefox: Settings > Network Settings > Manual proxy configuration
```

#### Mobile Devices
1. **Android**: Use Orbot app or configure WiFi proxy
2. **iOS**: Configure WiFi proxy in network settings

## Security Considerations

### Firewall Configuration

```bash
# Allow Tor traffic
sudo ufw allow 9050/tcp
sudo ufw allow 9040/tcp
sudo ufw allow 53/tcp
sudo ufw allow 53/udp

# Allow WiFi access point
sudo ufw allow from 192.168.4.0/24

# Check firewall status
sudo ufw status
```

### Tor Service Security

```bash
# Check Tor service permissions
ls -la /var/lib/tor/
ls -la /var/log/tor/

# Verify Tor is running as correct user
ps aux | grep tor
```

## Verification

After completing this phase, you should have:
- ✅ Tor service installed and running
- ✅ SOCKS proxy available on port 9050
- ✅ DNS proxy available on port 53
- ✅ iptables rules configured for Tor routing
- ✅ WiFi access point "OnionRouter" active
- ✅ All traffic routing through Tor network

## Troubleshooting

### Common Issues

**Tor Service Won't Start**
- Check configuration syntax: `sudo tor --verify-config`
- Check logs: `sudo journalctl -u tor -f`
- Verify permissions: `ls -la /var/lib/tor/`

**No Internet Access Through Tor**
- Check iptables rules: `sudo iptables -L -n`
- Verify Tor is running: `sudo systemctl status tor`
- Test SOCKS proxy: `curl --socks5 192.168.1.100:9050 ifconfig.me`

**WiFi Access Point Not Working**
- Check hostapd status: `sudo systemctl status hostapd`
- Verify interface configuration: `ip addr show wlan0`
- Check dnsmasq: `sudo systemctl status dnsmasq`

**Slow Performance**
- Check Tor circuit: `sudo -u debian-tor tor --list-fingerprint`
- Monitor system resources: `htop`
- Consider using different exit nodes

## Next Steps

Once you've completed this phase, proceed to [Phase 5: DNS Privacy and Ad Blocking](../phases/05-dns-privacy.md) to install and configure Pi-hole for enhanced privacy and ad blocking.

## Support

If you encounter issues:
1. Check Tor documentation: https://www.torproject.org/docs/
2. Verify service status: `sudo systemctl status tor`
3. Check logs: `sudo journalctl -u tor -f`
4. Test configuration: `sudo tor --verify-config`
