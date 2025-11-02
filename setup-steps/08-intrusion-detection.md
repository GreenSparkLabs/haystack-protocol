# Phase 8: Intrusion Detection and Monitoring

**Time Required**: 1-2 hours  
**Difficulty**: Advanced  
**Steps**: 20-22

This phase covers implementing advanced security monitoring and intrusion detection systems to protect your Tor Gateway from attacks and unauthorized access.

## Prerequisites

- Completed [Phase 7: Security Hardening](../phases/07-security-hardening.md)
- UFW firewall configured
- SSH security hardened
- SSH access to your Raspberry Pi
- Understanding of security monitoring concepts

## Step 20: Install and Configure Fail2Ban

```bash
# Install Fail2Ban
sudo apt install fail2ban -y

# Create Fail2Ban configuration
sudo nano /etc/fail2ban/jail.local
```

Add Fail2Ban configuration:

```bash
[DEFAULT]
# Ban hosts for one hour
bantime = 3600

# Override /etc/fail2ban/jail.d/00-firewalld.conf
banaction = ufw

# Look for failures in the last 10 minutes
findtime = 600

# Ban after 3 failures
maxretry = 3

[sshd]
enabled = true
port = ssh
filter = sshd
logpath = /var/log/auth.log
maxretry = 3
bantime = 3600

[apache]
enabled = true
port = http,https
filter = apache-auth
logpath = /var/log/apache2/*error.log
maxretry = 3

[apache-noscript]
enabled = true
port = http,https
filter = apache-noscript
logpath = /var/log/apache2/*error.log
maxretry = 3

[apache-overflows]
enabled = true
port = http,https
filter = apache-overflows
logpath = /var/log/apache2/*error.log
maxretry = 3

[apache-nohome]
enabled = true
port = http,https
filter = apache-nohome
logpath = /var/log/apache2/*error.log
maxretry = 3

[apache-badbots]
enabled = true
port = http,https
filter = apache-badbots
logpath = /var/log/apache2/*access.log
maxretry = 3

[apache-fakegooglebot]
enabled = true
port = http,https
filter = apache-fakegooglebot
logpath = /var/log/apache2/*access.log
maxretry = 3

[apache-modsecurity]
enabled = true
port = http,https
filter = apache-modsecurity
logpath = /var/log/apache2/*error.log
maxretry = 3

[apache-shellshock]
enabled = true
port = http,https
filter = apache-shellshock
logpath = /var/log/apache2/*error.log
maxretry = 3

[lighttpd-auth]
enabled = true
port = http,https
filter = lighttpd-auth
logpath = /var/log/lighttpd/error.log
maxretry = 3

[nginx-http-auth]
enabled = true
port = http,https
filter = nginx-http-auth
logpath = /var/log/nginx/error.log
maxretry = 3

[nginx-limit-req]
enabled = true
port = http,https
filter = nginx-limit-req
logpath = /var/log/nginx/error.log
maxretry = 3

[nginx-botsearch]
enabled = true
port = http,https
filter = nginx-botsearch
logpath = /var/log/nginx/access.log
maxretry = 3

[php-url-fopen]
enabled = true
port = http,https
filter = php-url-fopen
logpath = /var/log/nginx/access.log
maxretry = 3
```

### Start and Enable Fail2Ban

```bash
# Start Fail2Ban service
sudo systemctl start fail2ban

# Enable Fail2Ban service
sudo systemctl enable fail2ban

# Check status
sudo systemctl status fail2ban
```

## Step 21: Set Up SNORT (Advanced)

### Install SNORT

```bash
# Install SNORT and dependencies
sudo apt install snort -y

# Configure SNORT
sudo nano /etc/snort/snort.conf
```

Add SNORT configuration:

```bash
# Set network variables
ipvar HOME_NET 192.168.1.0/24
ipvar EXTERNAL_NET !$HOME_NET
ipvar HTTP_SERVERS $HOME_NET
ipvar HTTP_PORTS 80
ipvar ORACLE_PORTS 1521
ipvar SSH_PORTS 22
ipvar FTP_PORTS 21
ipvar DNS_SERVERS $HOME_NET
ipvar SMTP_SERVERS $HOME_NET
ipvar SQL_SERVERS $HOME_NET
ipvar TELNET_SERVERS $HOME_NET
ipvar AIM_SERVERS $HOME_NET
ipvar DNP3_SERVER $HOME_NET
ipvar DNP3_CLIENT $HOME_NET
ipvar MODBUS_SERVER $HOME_NET
ipvar MODBUS_CLIENT $HOME_NET
ipvar ENIP_SERVER $HOME_NET
ipvar ENIP_CLIENT $HOME_NET
ipvar HTTP_PORTS 80
ipvar SHELLCODE_PORTS !80
ipvar ORACLE_PORTS 1521
ipvar SSH_PORTS 22
ipvar FTP_PORTS 21
ipvar VARNAMES <[HOME_NET],[EXTERNAL_NET],[HTTP_SERVERS],[SHELLCODE_PORTS],[ORACLE_PORTS],[SSH_PORTS],[FTP_PORTS]>

# Configure output plugins
output unified2: filename snort.log, limit 128
output alert_syslog: LOG_AUTH LOG_ALERT
output log_tcpdump: tcpdump.log
output database: log, mysql, user=snort password=snort dbname=snort host=localhost
```

### Create SNORT Rules

```bash
# Create custom SNORT rules
sudo nano /etc/snort/rules/local.rules
```

Add custom rules:

```bash
# Custom rules for Tor Gateway
alert tcp $EXTERNAL_NET any -> $HOME_NET 22 (msg:"SSH Brute Force Attempt"; flags:S; threshold:type both, track by_src, count 5, seconds 60; sid:1000001; rev:1;)

alert tcp $EXTERNAL_NET any -> $HOME_NET 80 (msg:"HTTP Suspicious Request"; content:"/admin"; nocase; sid:1000002; rev:1;)

alert tcp $EXTERNAL_NET any -> $HOME_NET 9050 (msg:"Tor SOCKS Proxy Access Attempt"; flags:S; sid:1000003; rev:1;)

alert udp $EXTERNAL_NET any -> $HOME_NET 53 (msg:"DNS Query from External Network"; sid:1000004; rev:1;)

alert tcp $EXTERNAL_NET any -> $HOME_NET 51820 (msg:"WireGuard Port Scan"; flags:S; sid:1000005; rev:1;)
```

### Start SNORT Service

```bash
# Create SNORT service
sudo nano /etc/systemd/system/snort.service
```

Add service configuration:

```ini
[Unit]
Description=SNORT Network Intrusion Detection System
After=network.target

[Service]
Type=simple
ExecStart=/usr/bin/snort -D -u snort -g snort -c /etc/snort/snort.conf -i eth0
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Enable and start SNORT:

```bash
# Enable SNORT service
sudo systemctl enable snort

# Start SNORT service
sudo systemctl start snort

# Check status
sudo systemctl status snort
```

## Step 22: Configure Log Monitoring

### Set Up Log Monitoring Script

```bash
# Create comprehensive log monitoring script
sudo nano /usr/local/bin/log-monitor.sh
```

Add log monitoring script:

```bash
#!/bin/bash
# Comprehensive log monitoring script

LOG_FILE="/var/log/security-monitor.log"
ALERT_EMAIL="admin@yourdomain.com"  # Change to your email

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# Function to send alerts
send_alert() {
    local message="$1"
    local severity="$2"
    
    log_message "ALERT [$severity]: $message"
    
    # Send email alert (if configured)
    if [ -n "$ALERT_EMAIL" ]; then
        echo "$message" | mail -s "Security Alert - $severity" "$ALERT_EMAIL"
    fi
}

echo "=== Security Log Monitoring Started ==="
log_message "Security monitoring started"

# Check for failed SSH login attempts
failed_ssh=$(grep "Failed password" /var/log/auth.log | grep "$(date '+%b %d')" | wc -l)
if [ "$failed_ssh" -gt 10 ]; then
    send_alert "High number of failed SSH attempts: $failed_ssh" "HIGH"
fi

# Check for suspicious network activity
suspicious_connections=$(netstat -an | grep ESTABLISHED | wc -l)
if [ "$suspicious_connections" -gt 50 ]; then
    send_alert "High number of established connections: $suspicious_connections" "MEDIUM"
fi

# Check for port scans
port_scans=$(grep "Port scan" /var/log/snort/alert | grep "$(date '+%Y-%m-%d')" | wc -l)
if [ "$port_scans" -gt 5 ]; then
    send_alert "Multiple port scans detected: $port_scans" "HIGH"
fi

# Check for Tor circuit issues
tor_errors=$(grep "ERROR" /var/log/tor/notices.log | grep "$(date '+%Y-%m-%d')" | wc -l)
if [ "$tor_errors" -gt 10 ]; then
    send_alert "Multiple Tor errors detected: $tor_errors" "MEDIUM"
fi

# Check for Pi-hole issues
pihole_errors=$(grep "ERROR" /var/log/pihole.log | grep "$(date '+%Y-%m-%d')" | wc -l)
if [ "$pihole_errors" -gt 5 ]; then
    send_alert "Pi-hole errors detected: $pihole_errors" "MEDIUM"
fi

# Check for system resource issues
cpu_usage=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | awk -F'%' '{print $1}')
if (( $(echo "$cpu_usage > 80" | bc -l) )); then
    send_alert "High CPU usage: $cpu_usage%" "MEDIUM"
fi

memory_usage=$(free | grep Mem | awk '{printf "%.2f", $3/$2 * 100.0}')
if (( $(echo "$memory_usage > 80" | bc -l) )); then
    send_alert "High memory usage: $memory_usage%" "MEDIUM"
fi

disk_usage=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$disk_usage" -gt 80 ]; then
    send_alert "High disk usage: $disk_usage%" "HIGH"
fi

# Check for unusual network traffic
unusual_traffic=$(iftop -t -s 10 -L 10 2>/dev/null | grep -c "=>")
if [ "$unusual_traffic" -gt 20 ]; then
    send_alert "Unusual network traffic detected" "MEDIUM"
fi

log_message "Security monitoring completed"
echo "=== Security Log Monitoring Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/log-monitor.sh
```

### Set Up Log Monitoring Cron Job

```bash
# Add log monitoring to crontab
sudo crontab -e
```

Add monitoring cron job:

```bash
# Run log monitoring every 15 minutes
*/15 * * * * /usr/local/bin/log-monitor.sh
```

## Advanced Monitoring Features

### Set Up Real-time Alerts

```bash
# Create real-time alert script
sudo nano /usr/local/bin/real-time-alerts.sh
```

Add real-time alert script:

```bash
#!/bin/bash
# Real-time security alerts

# Monitor SSH attempts in real-time
tail -f /var/log/auth.log | grep "Failed password" | while read line; do
    echo "$(date): SSH Brute Force Attempt: $line" >> /var/log/security-alerts.log
    # Send immediate alert
    echo "SSH Brute Force Attempt: $line" | mail -s "URGENT: SSH Attack" admin@yourdomain.com
done
```

### Set Up Network Traffic Monitoring

```bash
# Install network monitoring tools
sudo apt install iftop nethogs -y

# Create network monitoring script
sudo nano /usr/local/bin/network-monitor.sh
```

Add network monitoring script:

```bash
#!/bin/bash
# Network traffic monitoring

echo "=== Network Traffic Report ==="
echo "Date: $(date)"
echo ""

# Show top connections
echo "Top Network Connections:"
ss -tuln | head -20
echo ""

# Show bandwidth usage
echo "Bandwidth Usage:"
iftop -t -s 10 -L 10
echo ""

# Show network statistics
echo "Network Statistics:"
cat /proc/net/dev
echo ""

# Show active connections
echo "Active Connections:"
netstat -an | grep ESTABLISHED | wc -l
echo ""

echo "=== Network Report Complete ==="
```

## Testing Intrusion Detection

### Test Fail2Ban

```bash
# Check Fail2Ban status
sudo fail2ban-client status

# Check specific jail status
sudo fail2ban-client status sshd

# Test ban (be careful!)
# Try to SSH with wrong password multiple times
# Check if IP gets banned
```

### Test SNORT

```bash
# Check SNORT status
sudo systemctl status snort

# View SNORT alerts
sudo tail -f /var/log/snort/alert

# Test SNORT rules
sudo snort -c /etc/snort/snort.conf -T
```

### Test Log Monitoring

```bash
# Run log monitoring script
sudo /usr/local/bin/log-monitor.sh

# Check security log
tail -f /var/log/security-monitor.log

# Check alert log
tail -f /var/log/security-alerts.log
```

## Verification

After completing this phase, you should have:
- ✅ Fail2Ban installed and configured
- ✅ SNORT intrusion detection active
- ✅ Log monitoring scripts running
- ✅ Real-time security alerts configured
- ✅ Network traffic monitoring active
- ✅ Automated security reporting

## Troubleshooting

### Common Issues

**Fail2Ban Not Working**
- Check configuration: `sudo fail2ban-client status`
- Verify log paths: `sudo fail2ban-client status sshd`
- Check UFW integration: `sudo ufw status`

**SNORT Not Starting**
- Check configuration: `sudo snort -c /etc/snort/snort.conf -T`
- Verify network interface: `ip link show`
- Check permissions: `ls -la /var/log/snort/`

**Log Monitoring Issues**
- Check script permissions: `ls -la /usr/local/bin/log-monitor.sh`
- Verify cron job: `sudo crontab -l`
- Check log files: `tail -f /var/log/security-monitor.log`

## Next Steps

Once you've completed this phase, proceed to [Phase 9: Performance Optimization and Monitoring](../phases/09-performance-optimization.md) to optimize system performance and set up comprehensive monitoring.

## Support

If you encounter issues:
1. Check service status: `sudo systemctl status <service>`
2. Verify configuration files
3. Check logs: `sudo journalctl -u <service> -f`
4. Test configurations: `sudo <service> -T`
