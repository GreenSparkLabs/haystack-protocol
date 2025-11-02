# Phase 5: DNS Privacy and Ad Blocking (Pi-hole)

**Time Required**: 1 hour  
**Difficulty**: Intermediate  
**Steps**: 12-14

This phase covers installing and configuring Pi-hole for DNS privacy, ad blocking, and integration with Tor for enhanced anonymity.

## Prerequisites

- Completed [Phase 4: Tor Proxy and Anonymity Setup](../phases/04-tor-setup.md)
- Tor service running and configured
- SSH access to your Raspberry Pi
- Understanding of DNS and ad blocking concepts

## Step 12: Install Pi-hole

```bash
# Download and install Pi-hole
curl -sSL https://install.pi-hole.net | bash
```

**During installation:**
- Select your network interface (eth0)
- Choose upstream DNS providers (Google, Cloudflare)
- Set admin password for web interface
- Enable web interface

### Pi-hole Installation Options

```bash
# For automated installation with custom settings
curl -sSL https://install.pi-hole.net | bash /dev/stdin --unattended

# Or use the interactive installer
curl -sSL https://install.pi-hole.net | bash
```

## Step 13: Configure Pi-hole with Tor

```bash
# Edit Pi-hole configuration
sudo nano /etc/pihole/setupVars.conf
```

Add Tor integration:

```bash
PIHOLE_INTERFACE=eth0
IPV4_ADDRESS=192.168.1.100/24
QUERY_LOGGING=true
INSTALL_WEB_SERVER=true
INSTALL_WEB_INTERFACE=true
LIGHTTPD_ENABLED=true
BLOCKING_ENABLED=true
WEBPASSWORD=your_secure_password
```

### Configure Pi-hole DNS Settings

```bash
# Edit Pi-hole DNS configuration
sudo nano /etc/pihole/custom.list
```

Add custom DNS entries:

```bash
# Custom DNS entries for better privacy
192.168.1.100 onion.local
```

### Configure Upstream DNS Servers

```bash
# Edit upstream DNS configuration
sudo nano /etc/pihole/setupVars.conf
```

Add privacy-focused DNS servers:

```bash
# Privacy-focused upstream DNS servers
PIHOLE_DNS_1=1.1.1.1
PIHOLE_DNS_2=1.0.0.1
PIHOLE_DNS_3=9.9.9.9
PIHOLE_DNS_4=149.112.112.112
```

## Step 14: Enable DNS Over HTTPS (DoH)

```bash
# Install cloudflared
wget https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-arm64
sudo mv cloudflared-linux-arm64 /usr/local/bin/cloudflared
sudo chmod +x /usr/local/bin/cloudflared

# Configure DoH
sudo nano /etc/cloudflared/config.yml
```

Add configuration:

```yaml
proxy-dns: true
proxy-dns-address: 0.0.0.0
proxy-dns-port: 5053
proxy-dns-upstream:
  - https://1.1.1.1/dns-query
  - https://1.0.0.1/dns-query
  - https://9.9.9.9/dns-query
```

### Create DoH Service

```bash
# Create systemd service for cloudflared
sudo nano /etc/systemd/system/cloudflared.service
```

Add service configuration:

```ini
[Unit]
Description=Cloudflared DNS over HTTPS proxy
After=network.target

[Service]
Type=simple
User=cloudflared
ExecStart=/usr/local/bin/cloudflared --config /etc/cloudflared/config.yml
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

### Enable DoH Service

```bash
# Create cloudflared user
sudo useradd -r -s /bin/false cloudflared

# Set permissions
sudo chown cloudflared:cloudflared /usr/local/bin/cloudflared
sudo chown cloudflared:cloudflared /etc/cloudflared/config.yml

# Enable and start service
sudo systemctl enable cloudflared
sudo systemctl start cloudflared

# Check status
sudo systemctl status cloudflared
```

## Advanced Pi-hole Configuration

### Custom Block Lists

```bash
# Add additional block lists
sudo nano /etc/pihole/adlists.list
```

Add privacy and security block lists:

```bash
# Privacy-focused block lists
https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts
https://someonewhocares.org/hosts/zero/hosts
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/MobileFilter/sections/adservers.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/BaseFilter/sections/adservers.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/adservers.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/mobile.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/tracking.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/all.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/international.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/spyware.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/windows.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/mac.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/android.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/ios.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/iot.txt
https://raw.githubusercontent.com/AdguardTeam/AdguardFilters/master/SpywareFilter/sections/goodbye.txt
```

### Update Block Lists

```bash
# Update gravity database
sudo pihole -g

# Check block list status
sudo pihole -g -f
```

### Custom DNS Records

```bash
# Add custom DNS records
sudo nano /etc/pihole/custom.list
```

Add local network records:

```bash
# Local network custom DNS records
192.168.1.100 router.local
192.168.1.100 tor.local
192.168.1.100 pihole.local
192.168.4.1 onion.local
```

## Pi-hole Web Interface Configuration

### Access Web Interface

1. **Open browser** to `http://192.168.1.100/admin`
2. **Login** with admin password set during installation
3. **Configure settings**:
   - DNS settings
   - Block lists
   - Whitelist/blacklist
   - Query log settings

### Configure Query Logging

```bash
# Enable detailed query logging
sudo nano /etc/pihole/pihole-FTL.conf
```

Add logging configuration:

```bash
# Enhanced query logging
DBINTERVAL=60.0
MAXLOGAGE=7.0
QUERYLOGGING=true
PRIVACYMODE=false
RESOLVE_IPV4=true
RESOLVE_IPV6=true
```

## Integration with Tor

### Configure Tor DNS Integration

```bash
# Edit Tor configuration for Pi-hole integration
sudo nano /etc/tor/torrc
```

Add Pi-hole integration:

```bash
# Pi-hole integration
DNSPort 53
DNSListenAddress 192.168.1.100
```

### Configure iptables for Pi-hole

```bash
# Update iptables script for Pi-hole
sudo nano /etc/iptables-tor.sh
```

Add Pi-hole rules:

```bash
# Allow Pi-hole DNS
iptables -A INPUT -p udp --dport 53 -j ACCEPT
iptables -A INPUT -p tcp --dport 53 -j ACCEPT
iptables -A INPUT -p tcp --dport 80 -j ACCEPT

# Allow Pi-hole web interface
iptables -A INPUT -p tcp --dport 80 -s 192.168.1.0/24 -j ACCEPT
```

## Testing Pi-hole Configuration

### Test DNS Resolution

```bash
# Test DNS resolution
nslookup google.com 192.168.1.100

# Test blocked domains
nslookup doubleclick.net 192.168.1.100
nslookup googleadservices.com 192.168.1.100

# Test DoH
dig @127.0.0.1 -p 5053 google.com
```

### Test Ad Blocking

```bash
# Test ad blocking
curl -H "Host: doubleclick.net" http://192.168.1.100/
# Should return Pi-hole block page

# Test tracking protection
curl -H "Host: google-analytics.com" http://192.168.1.100/
# Should return Pi-hole block page
```

### Monitor Pi-hole Activity

```bash
# Check Pi-hole status
sudo systemctl status pihole-FTL

# View query log
sudo pihole -t

# Check statistics
sudo pihole -c -e
```

## Client Configuration

### Configure Devices to Use Pi-hole

#### Windows
1. **Network Settings**:
   - Go to Network & Internet > Change adapter options
   - Right-click network adapter > Properties
   - Select "Internet Protocol Version 4 (TCP/IPv4)" > Properties
   - Select "Use the following DNS server addresses"
   - Preferred: 192.168.1.100, Alternate: 1.1.1.1

#### macOS
1. **System Preferences**:
   - Go to Network > Advanced > DNS
   - Add 192.168.1.100 to DNS servers list
   - Move to top of list

#### Linux
```bash
# Edit resolv.conf
sudo nano /etc/resolv.conf

# Add Pi-hole as primary DNS
nameserver 192.168.1.100
nameserver 1.1.1.1
```

#### Router Configuration
1. **Access router admin panel**
2. **Navigate to DNS settings**
3. **Set primary DNS**: 192.168.1.100
4. **Set secondary DNS**: 1.1.1.1

## Verification

After completing this phase, you should have:
- ✅ Pi-hole installed and running
- ✅ Web interface accessible at http://192.168.1.100/admin
- ✅ DNS over HTTPS (DoH) configured
- ✅ Custom block lists loaded
- ✅ Tor DNS integration working
- ✅ Ad blocking active on network

## Troubleshooting

### Common Issues

**Pi-hole Not Blocking Ads**
- Check block lists are loaded: `sudo pihole -g`
- Verify DNS settings on client devices
- Test with `nslookup doubleclick.net 192.168.1.100`

**Web Interface Not Accessible**
- Check lighttpd status: `sudo systemctl status lighttpd`
- Verify firewall allows port 80
- Check Pi-hole status: `sudo systemctl status pihole-FTL`

**DNS Resolution Issues**
- Check Pi-hole configuration: `sudo pihole -c`
- Verify upstream DNS servers
- Test with `dig @192.168.1.100 google.com`

**DoH Not Working**
- Check cloudflared status: `sudo systemctl status cloudflared`
- Verify configuration: `sudo cloudflared --config /etc/cloudflared/config.yml`
- Test with `dig @127.0.0.1 -p 5053 google.com`

## Next Steps

Once you've completed this phase, proceed to [Phase 6: Advanced Router Features](../phases/06-advanced-router.md) to explore OpenWrt as an alternative router solution.

## Support

If you encounter issues:
1. Check Pi-hole documentation: https://docs.pi-hole.net/
2. Verify service status: `sudo systemctl status pihole-FTL`
3. Check logs: `sudo journalctl -u pihole-FTL -f`
4. Test DNS resolution: `nslookup google.com 192.168.1.100`
