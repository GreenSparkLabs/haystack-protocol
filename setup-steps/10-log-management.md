# Phase 10: Log Management and Storage Optimization

**Time Required**: 1-2 hours  
**Difficulty**: Intermediate  
**Steps**: 28-36

This phase covers implementing comprehensive log management and storage optimization to ensure your Tor Gateway runs efficiently without running out of disk space.

## Prerequisites

- Completed [Phase 9: Performance Optimization and Monitoring](../phases/09-performance-optimization.md)
- Performance monitoring configured
- SSH access to your Raspberry Pi
- Understanding of log management concepts

## Step 28: Configure System Log Rotation

### Install and Configure Logrotate

```bash
# Install logrotate (usually pre-installed)
sudo apt install logrotate -y

# Create custom logrotate configuration
sudo nano /etc/logrotate.d/raspberry-pi-tor-gateway
```

Add comprehensive log rotation configuration:

```bash
# System logs - keep 7 days, compress after 1 day
/var/log/syslog {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
    postrotate
        /bin/kill -HUP `cat /var/run/rsyslogd.pid 2> /dev/null` 2> /dev/null || true
    endscript
}

# Authentication logs - keep 14 days
/var/log/auth.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
    postrotate
        /bin/kill -HUP `cat /var/run/rsyslogd.pid 2> /dev/null` 2> /dev/null || true
    endscript
}

# Kernel logs - keep 7 days
/var/log/kern.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
    postrotate
        /bin/kill -HUP `cat /var/run/rsyslogd.pid 2> /dev/null` 2> /dev/null || true
    endscript
}

# DHCP server logs - keep 7 days
/var/log/dhcpd.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
    postrotate
        /bin/systemctl reload isc-dhcp-server > /dev/null 2>&1 || true
    endscript
}

# Custom application logs
/var/log/tor/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 debian-tor debian-tor
    postrotate
        /bin/systemctl reload tor > /dev/null 2>&1 || true
    endscript
}

# Pi-hole logs - keep 30 days (important for analysis)
/var/log/pihole.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 pihole pihole
    postrotate
        /bin/systemctl reload pihole-FTL > /dev/null 2>&1 || true
    endscript
}

# Security monitoring logs - keep 14 days
/var/log/security-monitor.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
}

# VLAN monitoring logs - keep 7 days
/var/log/vlan-monitor.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
}
```

## Step 29: Configure Journal Log Management

### Set Up Systemd Journal Limits

```bash
# Configure journald for limited storage
sudo nano /etc/systemd/journald.conf
```

Add/modify these settings:

```bash
[Journal]
# Limit journal size to 100MB
SystemMaxUse=100M
# Keep only 7 days of logs
MaxRetentionSec=7d
# Compress old logs
Compress=yes
# Don't store logs on disk if space is low
Storage=auto
# Forward to syslog
ForwardToSyslog=yes
```

### Apply Journal Configuration

```bash
# Restart journald to apply changes
sudo systemctl restart systemd-journald

# Clean existing journal logs
sudo journalctl --vacuum-time=7d
sudo journalctl --vacuum-size=100M
```

## Step 30: Configure Pi-hole Log Management

### Set Up Pi-hole Log Rotation

```bash
# Create Pi-hole specific log rotation
sudo nano /etc/logrotate.d/pihole-custom
```

Add Pi-hole log management:

```bash
# Pi-hole query logs - keep 30 days for analysis
/var/log/pihole.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 pihole pihole
    postrotate
        /bin/systemctl reload pihole-FTL > /dev/null 2>&1 || true
    endscript
}

# Pi-hole error logs - keep 14 days
/var/log/pihole-FTL.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 644 pihole pihole
    postrotate
        /bin/systemctl reload pihole-FTL > /dev/null 2>&1 || true
    endscript
}

# Pi-hole access logs - keep 7 days
/var/log/lighttpd/access.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 www-data www-data
    postrotate
        /bin/systemctl reload lighttpd > /dev/null 2>&1 || true
    endscript
}
```

### Configure Pi-hole Database Cleanup

```bash
# Create Pi-hole database cleanup script
sudo nano /usr/local/bin/pihole-cleanup.sh
```

Add database cleanup script:

```bash
#!/bin/bash
# Pi-hole database cleanup script

echo "Starting Pi-hole database cleanup..."

# Clean queries older than 30 days
sqlite3 /etc/pihole/pihole-FTL.db "DELETE FROM queries WHERE timestamp < (strftime('%s', 'now') - 2592000);"

# Clean network table of old entries
sqlite3 /etc/pihole/pihole-FTL.db "DELETE FROM network WHERE lastSeen < (strftime('%s', 'now') - 2592000);"

# Vacuum database to reclaim space
sqlite3 /etc/pihole/pihole-FTL.db "VACUUM;"

# Restart Pi-hole FTL to apply changes
systemctl restart pihole-FTL

echo "Pi-hole database cleanup completed"
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/pihole-cleanup.sh
```

## Step 31: Configure Tor Log Management

### Set Up Tor Log Rotation

```bash
# Create Tor log rotation configuration
sudo nano /etc/logrotate.d/tor-custom
```

Add Tor log management:

```bash
# Tor notices log - keep 7 days
/var/log/tor/notices.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 debian-tor debian-tor
    postrotate
        /bin/systemctl reload tor > /dev/null 2>&1 || true
    endscript
}

# Tor debug logs - keep 3 days (can be large)
/var/log/tor/debug.log {
    daily
    rotate 3
    compress
    delaycompress
    missingok
    notifempty
    create 644 debian-tor debian-tor
    postrotate
        /bin/systemctl reload tor > /dev/null 2>&1 || true
    endscript
}

# Tor access logs - keep 7 days
/var/log/tor/access.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 644 debian-tor debian-tor
    postrotate
        /bin/systemctl reload tor > /dev/null 2>&1 || true
    endscript
}
```

## Step 32: Create Automated Cleanup Scripts

### Create System Cleanup Script

```bash
# Create comprehensive system cleanup script
sudo nano /usr/local/bin/system-cleanup.sh
```

Add system cleanup script:

```bash
#!/bin/bash
# Comprehensive system cleanup script

echo "=== System Cleanup Started at $(date) ==="

# Clean package cache
echo "Cleaning package cache..."
apt clean
apt autoremove -y

# Clean temporary files
echo "Cleaning temporary files..."
find /tmp -type f -atime +7 -delete 2>/dev/null
find /var/tmp -type f -atime +7 -delete 2>/dev/null

# Clean old log files
echo "Cleaning old log files..."
find /var/log -name "*.log.*" -type f -mtime +7 -delete 2>/dev/null
find /var/log -name "*.gz" -type f -mtime +14 -delete 2>/dev/null

# Clean journal logs
echo "Cleaning journal logs..."
journalctl --vacuum-time=7d
journalctl --vacuum-size=100M

# Clean Pi-hole database
echo "Cleaning Pi-hole database..."
/usr/local/bin/pihole-cleanup.sh

# Clean Tor cache (be careful with this)
echo "Cleaning Tor cache..."
systemctl stop tor
rm -rf /var/lib/tor/cached-*
systemctl start tor

# Clean user caches
echo "Cleaning user caches..."
find /home -name ".cache" -type d -exec rm -rf {} + 2>/dev/null

# Clean old backups
echo "Cleaning old backups..."
find /home/pi/backups -name "*.tar.gz" -mtime +30 -delete 2>/dev/null

# Show disk usage after cleanup
echo ""
echo "=== Disk Usage After Cleanup ==="
df -h

echo ""
echo "=== System Cleanup Completed at $(date) ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/system-cleanup.sh
```

## Step 33: Set Up Automated Log Management

### Create Cron Jobs for Automated Cleanup

```bash
# Edit crontab for automated cleanup
sudo crontab -e
```

Add these cron jobs:

```bash
# Run system cleanup daily at 2 AM
0 2 * * * /usr/local/bin/system-cleanup.sh >> /var/log/cleanup.log 2>&1

# Run Pi-hole database cleanup weekly on Sunday at 3 AM
0 3 * * 0 /usr/local/bin/pihole-cleanup.sh >> /var/log/pihole-cleanup.log 2>&1

# Force logrotate daily at 1 AM
0 1 * * * /usr/sbin/logrotate /etc/logrotate.conf

# Clean old cleanup logs monthly
0 4 1 * * find /var/log -name "*cleanup.log*" -mtime +30 -delete
```

## Step 34: Create Storage Monitoring Script

### Create Storage Monitoring Script

```bash
# Create storage monitoring script
sudo nano /usr/local/bin/storage-monitor.sh
```

Add storage monitoring script:

```bash
#!/bin/bash
# Storage monitoring and alerting script

# Configuration
WARNING_THRESHOLD=80  # Percentage
CRITICAL_THRESHOLD=90 # Percentage
LOG_FILE="/var/log/storage-monitor.log"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# Get disk usage percentage
DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')

# Check disk usage
if [ "$DISK_USAGE" -ge "$CRITICAL_THRESHOLD" ]; then
    log_message "CRITICAL: Disk usage is ${DISK_USAGE}% - Running emergency cleanup"
    /usr/local/bin/system-cleanup.sh
    log_message "Emergency cleanup completed"
elif [ "$DISK_USAGE" -ge "$WARNING_THRESHOLD" ]; then
    log_message "WARNING: Disk usage is ${DISK_USAGE}% - Consider cleanup"
fi

# Show detailed disk usage
log_message "Disk usage: ${DISK_USAGE}%"
log_message "Top directories by size:"
du -sh /* 2>/dev/null | sort -hr | head -10 >> "$LOG_FILE"

# Check for large log files
log_message "Large log files (>100MB):"
find /var/log -type f -size +100M -exec ls -lh {} \; 2>/dev/null >> "$LOG_FILE"

# Check Pi-hole database size
if [ -f "/etc/pihole/pihole-FTL.db" ]; then
    PIHOLE_SIZE=$(du -h /etc/pihole/pihole-FTL.db | cut -f1)
    log_message "Pi-hole database size: $PIHOLE_SIZE"
fi

# Check Tor data directory size
if [ -d "/var/lib/tor" ]; then
    TOR_SIZE=$(du -sh /var/lib/tor | cut -f1)
    log_message "Tor data directory size: $TOR_SIZE"
fi
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/storage-monitor.sh
```

### Add Storage Monitoring to Cron

```bash
# Add storage monitoring to crontab
sudo crontab -e
```

Add storage monitoring cron job:

```bash
# Check storage usage every 6 hours
0 */6 * * * /usr/local/bin/storage-monitor.sh
```

## Step 35: Configure Log Levels for Storage Optimization

### Optimize Tor Logging

```bash
# Edit Tor configuration for minimal logging
sudo nano /etc/tor/torrc
```

Add optimized logging settings:

```bash
# Minimal logging for storage optimization
Log notice file /var/log/tor/notices.log
Log notice syslog
# Disable debug logging to save space
# Log debug file /var/log/tor/debug.log
```

### Optimize Pi-hole Logging

```bash
# Edit Pi-hole configuration
sudo nano /etc/pihole/pihole-FTL.conf
```

Add optimized logging settings:

```bash
# Optimize Pi-hole logging
DBINTERVAL=60.0
MAXLOGAGE=7.0
QUERYLOGGING=true
# Reduce log retention to 7 days
```

### Optimize System Logging

```bash
# Edit rsyslog configuration
sudo nano /etc/rsyslog.conf
```

Add optimized logging settings:

```bash
# Optimize system logging
# Reduce log verbosity
*.info;mail.none;authpriv.none;cron.none    /var/log/syslog
# Limit auth log size
auth,authpriv.*                 /var/log/auth.log
# Limit kernel log size
kern.*                          /var/log/kern.log
```

## Step 36: Create Log Management Dashboard

### Create Log Management Script

```bash
# Create log management dashboard
sudo nano /usr/local/bin/log-dashboard.sh
```

Add log management dashboard:

```bash
#!/bin/bash
# Log management dashboard

echo "=== Log Management Dashboard ==="
echo "Date: $(date)"
echo ""

# Show disk usage
echo "=== Disk Usage ==="
df -h /
echo ""

# Show log file sizes
echo "=== Log File Sizes ==="
find /var/log -type f -name "*.log" -exec ls -lh {} \; | sort -k5 -hr | head -10
echo ""

# Show largest directories
echo "=== Largest Directories ==="
du -sh /* 2>/dev/null | sort -hr | head -10
echo ""

# Show log rotation status
echo "=== Log Rotation Status ==="
logrotate -d /etc/logrotate.conf 2>&1 | grep -E "(considering|rotating|error)"
echo ""

# Show recent cleanup activity
echo "=== Recent Cleanup Activity ==="
if [ -f "/var/log/cleanup.log" ]; then
    tail -10 /var/log/cleanup.log
else
    echo "No cleanup log found"
fi
echo ""

# Show storage monitoring alerts
echo "=== Storage Monitoring Alerts ==="
if [ -f "/var/log/storage-monitor.log" ]; then
    tail -5 /var/log/storage-monitor.log
else
    echo "No storage monitoring log found"
fi
echo ""

# Show Pi-hole database size
if [ -f "/etc/pihole/pihole-FTL.db" ]; then
    echo "=== Pi-hole Database Size ==="
    ls -lh /etc/pihole/pihole-FTL.db
    echo "Database entries: $(sqlite3 /etc/pihole/pihole-FTL.db 'SELECT COUNT(*) FROM queries;')"
fi
echo ""

echo "=== Dashboard Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/log-dashboard.sh
```

## Testing Log Management

### Test Log Rotation

```bash
# Test logrotate configuration
sudo logrotate -d /etc/logrotate.conf

# Force log rotation
sudo logrotate -f /etc/logrotate.conf

# Check log files
ls -la /var/log/*.log*
```

### Test Cleanup Scripts

```bash
# Run system cleanup
sudo /usr/local/bin/system-cleanup.sh

# Check cleanup log
tail -f /var/log/cleanup.log

# Run Pi-hole cleanup
sudo /usr/local/bin/pihole-cleanup.sh

# Check Pi-hole cleanup log
tail -f /var/log/pihole-cleanup.log
```

### Test Storage Monitoring

```bash
# Run storage monitoring
sudo /usr/local/bin/storage-monitor.sh

# Check storage monitoring log
tail -f /var/log/storage-monitor.log

# Run log dashboard
sudo /usr/local/bin/log-dashboard.sh
```

## Verification

After completing this phase, you should have:
- ✅ Comprehensive log rotation configured
- ✅ Journal log limits set
- ✅ Pi-hole database cleanup automated
- ✅ Tor log management optimized
- ✅ Automated cleanup scripts running
- ✅ Storage monitoring active
- ✅ Log levels optimized for storage
- ✅ Log management dashboard available

## Troubleshooting

### Common Issues

**Log Rotation Not Working**
- Check logrotate configuration: `sudo logrotate -d /etc/logrotate.conf`
- Verify log file permissions
- Check logrotate status: `sudo systemctl status logrotate`

**Cleanup Scripts Failing**
- Check script permissions: `ls -la /usr/local/bin/*cleanup.sh`
- Verify cron jobs: `sudo crontab -l`
- Check cleanup logs: `tail -f /var/log/cleanup.log`

**Storage Monitoring Issues**
- Check storage monitoring script: `sudo /usr/local/bin/storage-monitor.sh`
- Verify cron job: `sudo crontab -l`
- Check storage log: `tail -f /var/log/storage-monitor.log`

## Next Steps

Once you've completed this phase, proceed to [Phase 11: VLAN Configuration and Network Segmentation](../phases/11-vlan-configuration.md) to implement advanced network segmentation with VLANs.

## Support

If you encounter issues:
1. Check log rotation: `sudo logrotate -d /etc/logrotate.conf`
2. Verify cleanup scripts: `sudo /usr/local/bin/system-cleanup.sh`
3. Check storage usage: `df -h`
4. Review logs: `tail -f /var/log/*.log`
