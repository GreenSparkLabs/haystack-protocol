# Phase 9: Performance Optimization and Monitoring

**Time Required**: 1 hour  
**Difficulty**: Intermediate  
**Steps**: 23-27

This phase covers optimizing system performance and setting up comprehensive monitoring to ensure your Tor Gateway runs efficiently and reliably.

## Prerequisites

- Completed [Phase 8: Intrusion Detection and Monitoring](../phases/08-intrusion-detection.md)
- Fail2Ban and SNORT configured
- SSH access to your Raspberry Pi
- Understanding of system performance concepts

## Step 23: System Optimization

### Optimize System Parameters

```bash
# Edit system parameters
sudo nano /etc/sysctl.conf
```

Add performance optimizations:

```bash
# Network performance optimizations
net.core.rmem_max = 16777216
net.core.wmem_max = 16777216
net.ipv4.tcp_rmem = 4096 65536 16777216
net.ipv4.tcp_wmem = 4096 65536 16777216
net.core.netdev_max_backlog = 5000
net.ipv4.tcp_congestion_control = bbr

# Security and performance
net.ipv4.tcp_syncookies = 1
net.ipv4.tcp_timestamps = 1
net.ipv4.tcp_window_scaling = 1
net.ipv4.tcp_sack = 1

# Memory management
vm.swappiness = 10
vm.dirty_ratio = 15
vm.dirty_background_ratio = 5

# File system optimizations
fs.file-max = 65536
```

Apply changes:

```bash
# Apply system parameters
sudo sysctl -p

# Make changes persistent
sudo sysctl --system
```

### Optimize Tor Performance

```bash
# Edit Tor configuration for performance
sudo nano /etc/tor/torrc
```

Add performance optimizations:

```bash
# Performance optimizations
MaxCircuitDirtiness 600
NewCircuitPeriod 30
CircuitBuildTimeout 10
LearnCircuitBuildTimeout 0
EnforceDistinctSubnets 1
```

### Optimize Pi-hole Performance

```bash
# Edit Pi-hole configuration
sudo nano /etc/pihole/pihole-FTL.conf
```

Add performance settings:

```bash
# Performance optimizations
DBINTERVAL=60.0
MAXLOGAGE=7.0
QUERYLOGGING=true
RESOLVE_IPV4=true
RESOLVE_IPV6=false
```

## Step 24: Set Up Automatic Updates

### Configure Unattended Upgrades

```bash
# Install unattended-upgrades
sudo apt install unattended-upgrades -y

# Configure automatic updates
sudo nano /etc/apt/apt.conf.d/50unattended-upgrades
```

Add configuration:

```bash
Unattended-Upgrade::Allowed-Origins {
    "${distro_id}:${distro_codename}";
    "${distro_id}:${distro_codename}-security";
    "${distro_id}ESMApps:${distro_codename}-apps-security";
    "${distro_id}ESM:${distro_codename}-infra-security";
};

Unattended-Upgrade::AutoFixInterruptedDpkg "true";
Unattended-Upgrade::MinimalSteps "true";
Unattended-Upgrade::Remove-Unused-Dependencies "true";
Unattended-Upgrade::Automatic-Reboot "false";
Unattended-Upgrade::Automatic-Reboot-Time "02:00";
```

### Enable Automatic Updates

```bash
# Enable automatic updates
sudo nano /etc/apt/apt.conf.d/20auto-upgrades
```

Add configuration:

```bash
APT::Periodic::Update-Package-Lists "1";
APT::Periodic::Unattended-Upgrade "1";
APT::Periodic::AutocleanInterval "7";
APT::Periodic::AutoremoveInterval "7";
```

## Step 25: Create Monitoring Scripts

### System Performance Monitor

```bash
# Create system performance monitoring script
sudo nano /usr/local/bin/performance-monitor.sh
```

Add performance monitoring script:

```bash
#!/bin/bash
# System performance monitoring script

LOG_FILE="/var/log/performance-monitor.log"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

echo "=== Performance Monitoring Started ==="
log_message "Performance monitoring started"

# CPU Usage
cpu_usage=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | awk -F'%' '{print $1}')
log_message "CPU Usage: $cpu_usage%"

# Memory Usage
memory_usage=$(free | grep Mem | awk '{printf "%.2f", $3/$2 * 100.0}')
log_message "Memory Usage: $memory_usage%"

# Disk Usage
disk_usage=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
log_message "Disk Usage: $disk_usage%"

# Network Connections
network_connections=$(netstat -an | grep ESTABLISHED | wc -l)
log_message "Network Connections: $network_connections"

# Tor Status
tor_status=$(systemctl is-active tor)
log_message "Tor Status: $tor_status"

# Pi-hole Status
pihole_status=$(systemctl is-active pihole-FTL)
log_message "Pi-hole Status: $pihole_status"

# WireGuard Status
wireguard_status=$(systemctl is-active wg-quick@wg0)
log_message "WireGuard Status: $wireguard_status"

# System Load
system_load=$(uptime | awk -F'load average:' '{print $2}')
log_message "System Load: $system_load"

# Temperature (if available)
if [ -f /sys/class/thermal/thermal_zone0/temp ]; then
    temp=$(cat /sys/class/thermal/thermal_zone0/temp)
    temp_c=$((temp/1000))
    log_message "CPU Temperature: ${temp_c}°C"
fi

log_message "Performance monitoring completed"
echo "=== Performance Monitoring Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/performance-monitor.sh
```

### Service Health Monitor

```bash
# Create service health monitoring script
sudo nano /usr/local/bin/service-monitor.sh
```

Add service monitoring script:

```bash
#!/bin/bash
# Service health monitoring script

LOG_FILE="/var/log/service-monitor.log"
ALERT_EMAIL="admin@yourdomain.com"  # Change to your email

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

# Function to send alerts
send_alert() {
    local service="$1"
    local status="$2"
    
    log_message "ALERT: Service $service is $status"
    
    # Send email alert (if configured)
    if [ -n "$ALERT_EMAIL" ]; then
        echo "Service $service is $status" | mail -s "Service Alert: $service" "$ALERT_EMAIL"
    fi
}

echo "=== Service Health Monitoring Started ==="
log_message "Service health monitoring started"

# Check critical services
services=("tor" "pihole-FTL" "wg-quick@wg0" "fail2ban" "ufw" "ssh")

for service in "${services[@]}"; do
    status=$(systemctl is-active "$service")
    
    if [ "$status" = "active" ]; then
        log_message "Service $service is running"
    else
        send_alert "$service" "$status"
        
        # Attempt to restart failed service
        if [ "$status" = "failed" ] || [ "$status" = "inactive" ]; then
            log_message "Attempting to restart $service"
            sudo systemctl restart "$service"
            
            # Check if restart was successful
            sleep 5
            new_status=$(systemctl is-active "$service")
            if [ "$new_status" = "active" ]; then
                log_message "Successfully restarted $service"
            else
                send_alert "$service" "failed to restart"
            fi
        fi
    fi
done

log_message "Service health monitoring completed"
echo "=== Service Health Monitoring Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/service-monitor.sh
```

## Step 26: Create Backup Scripts

### System Backup Script

```bash
# Create system backup script
sudo nano /usr/local/bin/system-backup.sh
```

Add backup script:

```bash
#!/bin/bash
# System backup script

BACKUP_DIR="/home/pi/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="tor-gateway-backup-$DATE.tar.gz"

# Create backup directory
mkdir -p "$BACKUP_DIR"

echo "=== System Backup Started ==="
echo "Backup file: $BACKUP_FILE"

# Create backup
sudo tar -czf "$BACKUP_DIR/$BACKUP_FILE" \
    /etc/tor/ \
    /etc/pihole/ \
    /etc/wireguard/ \
    /etc/fail2ban/ \
    /etc/ufw/ \
    /etc/ssh/ \
    /etc/iptables-tor.sh \
    /usr/local/bin/ \
    /var/log/tor/ \
    /var/log/pihole.log \
    /var/log/auth.log \
    /var/log/syslog

# Set permissions
sudo chown pi:pi "$BACKUP_DIR/$BACKUP_FILE"

# Remove old backups (keep last 7 days)
find "$BACKUP_DIR" -name "tor-gateway-backup-*.tar.gz" -mtime +7 -delete

echo "Backup completed: $BACKUP_DIR/$BACKUP_FILE"
echo "=== System Backup Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/system-backup.sh
```

### Configuration Backup Script

```bash
# Create configuration backup script
sudo nano /usr/local/bin/config-backup.sh
```

Add configuration backup script:

```bash
#!/bin/bash
# Configuration backup script

BACKUP_DIR="/home/pi/config-backups"
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="config-backup-$DATE.tar.gz"

# Create backup directory
mkdir -p "$BACKUP_DIR"

echo "=== Configuration Backup Started ==="
echo "Backup file: $BACKUP_FILE"

# Create configuration backup
sudo tar -czf "$BACKUP_DIR/$BACKUP_FILE" \
    /etc/tor/torrc \
    /etc/pihole/setupVars.conf \
    /etc/wireguard/wg0.conf \
    /etc/fail2ban/jail.local \
    /etc/ufw/user.rules \
    /etc/ssh/sshd_config \
    /etc/iptables-tor.sh \
    /etc/dhcpcd.conf \
    /etc/hostapd/hostapd.conf \
    /etc/dnsmasq.conf

# Set permissions
sudo chown pi:pi "$BACKUP_DIR/$BACKUP_FILE"

# Remove old backups (keep last 30 days)
find "$BACKUP_DIR" -name "config-backup-*.tar.gz" -mtime +30 -delete

echo "Configuration backup completed: $BACKUP_DIR/$BACKUP_FILE"
echo "=== Configuration Backup Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/config-backup.sh
```

## Step 27: Create Maintenance Checklist

### Maintenance Script

```bash
# Create maintenance checklist script
sudo nano /usr/local/bin/maintenance-checklist.sh
```

Add maintenance script:

```bash
#!/bin/bash
# Maintenance checklist script

LOG_FILE="/var/log/maintenance.log"

# Function to log messages
log_message() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" >> "$LOG_FILE"
}

echo "=== Maintenance Checklist Started ==="
log_message "Maintenance checklist started"

# 1. Check system updates
echo "1. Checking for system updates..."
updates=$(apt list --upgradable 2>/dev/null | wc -l)
if [ "$updates" -gt 1 ]; then
    log_message "System updates available: $((updates-1))"
    echo "   Updates available: $((updates-1))"
else
    log_message "System is up to date"
    echo "   System is up to date"
fi

# 2. Check disk space
echo "2. Checking disk space..."
disk_usage=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$disk_usage" -gt 80 ]; then
    log_message "WARNING: Disk usage is high: $disk_usage%"
    echo "   WARNING: Disk usage is high: $disk_usage%"
else
    log_message "Disk usage is normal: $disk_usage%"
    echo "   Disk usage is normal: $disk_usage%"
fi

# 3. Check service status
echo "3. Checking service status..."
services=("tor" "pihole-FTL" "wg-quick@wg0" "fail2ban" "ufw" "ssh")
for service in "${services[@]}"; do
    status=$(systemctl is-active "$service")
    if [ "$status" = "active" ]; then
        log_message "Service $service is running"
        echo "   $service: Running"
    else
        log_message "WARNING: Service $service is $status"
        echo "   $service: $status"
    fi
done

# 4. Check firewall status
echo "4. Checking firewall status..."
ufw_status=$(ufw status | grep "Status:" | awk '{print $2}')
if [ "$ufw_status" = "active" ]; then
    log_message "Firewall is active"
    echo "   Firewall: Active"
else
    log_message "WARNING: Firewall is $ufw_status"
    echo "   Firewall: $ufw_status"
fi

# 5. Check Tor circuit
echo "5. Checking Tor circuit..."
tor_circuit=$(sudo -u debian-tor tor --list-fingerprint 2>/dev/null | wc -l)
if [ "$tor_circuit" -gt 0 ]; then
    log_message "Tor circuit is active"
    echo "   Tor circuit: Active"
else
    log_message "WARNING: Tor circuit not found"
    echo "   Tor circuit: Not found"
fi

# 6. Check Pi-hole statistics
echo "6. Checking Pi-hole statistics..."
pihole_stats=$(pihole -c -e 2>/dev/null | grep "Queries" | awk '{print $2}')
if [ -n "$pihole_stats" ]; then
    log_message "Pi-hole queries today: $pihole_stats"
    echo "   Pi-hole queries today: $pihole_stats"
else
    log_message "WARNING: Pi-hole statistics not available"
    echo "   Pi-hole statistics: Not available"
fi

# 7. Check system resources
echo "7. Checking system resources..."
cpu_usage=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | awk -F'%' '{print $1}')
memory_usage=$(free | grep Mem | awk '{printf "%.2f", $3/$2 * 100.0}')
log_message "CPU usage: $cpu_usage%, Memory usage: $memory_usage%"
echo "   CPU usage: $cpu_usage%"
echo "   Memory usage: $memory_usage%"

# 8. Check log files
echo "8. Checking log files..."
log_files=("/var/log/tor/notices.log" "/var/log/pihole.log" "/var/log/auth.log" "/var/log/syslog")
for log_file in "${log_files[@]}"; do
    if [ -f "$log_file" ]; then
        size=$(du -h "$log_file" | awk '{print $1}')
        log_message "Log file $log_file size: $size"
        echo "   $log_file: $size"
    else
        log_message "WARNING: Log file $log_file not found"
        echo "   $log_file: Not found"
    fi
done

log_message "Maintenance checklist completed"
echo "=== Maintenance Checklist Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/maintenance-checklist.sh
```

## Set Up Automated Monitoring

### Create Cron Jobs

```bash
# Add monitoring cron jobs
sudo crontab -e
```

Add cron jobs:

```bash
# Performance monitoring every 5 minutes
*/5 * * * * /usr/local/bin/performance-monitor.sh

# Service monitoring every 10 minutes
*/10 * * * * /usr/local/bin/service-monitor.sh

# System backup daily at 2 AM
0 2 * * * /usr/local/bin/system-backup.sh

# Configuration backup weekly on Sunday at 3 AM
0 3 * * 0 /usr/local/bin/config-backup.sh

# Maintenance checklist daily at 6 AM
0 6 * * * /usr/local/bin/maintenance-checklist.sh
```

## Testing Performance Optimization

### Test System Performance

```bash
# Run performance monitoring
sudo /usr/local/bin/performance-monitor.sh

# Check performance log
tail -f /var/log/performance-monitor.log

# Run service monitoring
sudo /usr/local/bin/service-monitor.sh

# Check service log
tail -f /var/log/service-monitor.log
```

### Test Backup Scripts

```bash
# Run system backup
sudo /usr/local/bin/system-backup.sh

# Check backup directory
ls -la /home/pi/backups/

# Run configuration backup
sudo /usr/local/bin/config-backup.sh

# Check configuration backup directory
ls -la /home/pi/config-backups/
```

### Test Maintenance Checklist

```bash
# Run maintenance checklist
sudo /usr/local/bin/maintenance-checklist.sh

# Check maintenance log
tail -f /var/log/maintenance.log
```

## Verification

After completing this phase, you should have:
- ✅ System performance optimized
- ✅ Automatic updates configured
- ✅ Performance monitoring active
- ✅ Service health monitoring active
- ✅ Automated backup scripts running
- ✅ Maintenance checklist automated
- ✅ Comprehensive monitoring in place

## Troubleshooting

### Common Issues

**Performance Issues**
- Check system resources: `htop`
- Monitor disk usage: `df -h`
- Check network connections: `netstat -an`

**Monitoring Scripts Not Working**
- Check script permissions: `ls -la /usr/local/bin/`
- Verify cron jobs: `sudo crontab -l`
- Check log files: `tail -f /var/log/*.log`

**Backup Issues**
- Check backup directory permissions
- Verify disk space for backups
- Test backup scripts manually

## Next Steps

Once you've completed this phase, proceed to [Phase 10: Log Management and Storage Optimization](../phases/10-log-management.md) to implement comprehensive log management and storage optimization.

## Support

If you encounter issues:
1. Check system resources: `htop` and `df -h`
2. Verify service status: `sudo systemctl status <service>`
3. Check logs: `sudo journalctl -u <service> -f`
4. Test scripts manually: `sudo /usr/local/bin/<script>.sh`
