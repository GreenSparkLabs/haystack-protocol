# Phase 1: Intel NUC Hardware Setup and OS Installation

## Overview
This guide covers setting up an Intel NUC (specifically the NUC10FNH) for the advanced traffic anonymization system with cached patterns and continuous background traffic. The NUC provides superior performance for high-volume traffic generation, real-time monitoring, and sophisticated behavioral simulation using the 90% cached + 10% random approach.

## Hardware Requirements

### Minimum Configuration (Advanced Traffic Anonymization)
- **Intel NUC10FNH** (i5-10210U or i7-10710U)
- **16GB DDR4-2666 RAM** (2x8GB SO-DIMM) - **Minimum for cached pattern system**
- **256GB NVMe SSD** (M.2 2280) - **OS and pattern database**
- **Gigabit Ethernet connection**
- **Active cooling solution**
- **Quality power supply (65W+)**

### Recommended Configuration (Optimized for Cached Patterns)
- **Intel NUC10FNH** (i7-10710U - 6 cores, 12 threads)
- **32GB DDR4-2666 RAM** (2x16GB SO-DIMM) - **Ideal for 500+ cached patterns**
- **512GB NVMe SSD** (M.2 2280) - **OS and pattern database**
- **1TB 2.5" SSD** (SATA) - **Packet capture and continuous background traffic logs**
- **Gigabit Ethernet** (primary)
- **USB 3.0 Ethernet adapter** (optional secondary interface)
- **Professional cooling solution**
- **UPS backup power**

### High-Performance Configuration (Enterprise-Grade)
- **Intel NUC10FNH** (i7-10710U)
- **64GB DDR4-2666 RAM** (2x32GB SO-DIMM) - **Maximum cached pattern capacity**
- **1TB NVMe SSD** (M.2 2280) - **OS and extensive pattern database**
- **2TB 2.5" SSD** (SATA) - **High-volume packet capture and analytics**
- **2.5GbE Ethernet adapter** (Thunderbolt 3) - **High-bandwidth background traffic**
- **Advanced cooling with temperature monitoring**
- **Professional UPS with network management**

### Advanced Traffic Anonymization System Benefits on NUC:
- **CPU Performance**: 6-core/12-thread Intel i7 handles 100+ concurrent users with cached patterns
- **Memory Efficiency**: 32GB RAM supports 1000+ cached realistic patterns
- **Storage Optimization**: NVMe SSD provides fast pattern database access
- **Network Performance**: 2.5GbE supports high-volume continuous background traffic
- **Scalability**: Enterprise-grade performance for large-scale anonymization
- **Resource Management**: Advanced cooling and power management for 24/7 operation

### Performance Expectations for Advanced System:
- **Cached Pattern Processing**: 10-20x faster than Pi 4 due to x86 architecture
- **Memory Bandwidth**: DDR4-2666 provides excellent pattern database access
- **Storage I/O**: NVMe SSD enables instant pattern retrieval
- **Network Throughput**: 2.5GbE supports enterprise-level background traffic
- **Concurrent Users**: 100+ users with full anonymization features
- **Pattern Database**: 1000+ realistic patterns with room for expansion

## Step 1: Hardware Assembly

### 1.1 Install RAM
```bash
# Power off and unplug the NUC
# Remove the bottom cover (4 screws)
# Install DDR4 SO-DIMM modules in both slots
# Ensure proper seating and retention clips engaged
```

### 1.2 Install Storage
```bash
# Install NVMe SSD in M.2 slot (2280 form factor)
# Install 2.5" SSD in SATA bay (if using)
# Secure with provided screws
# Replace bottom cover
```

### 1.3 Install Cooling Solution
```bash
# Remove stock thermal paste
# Apply high-quality thermal compound
# Install aftermarket cooling solution if needed
# Ensure proper airflow for sustained operation
```

## Step 2: BIOS Configuration

### 2.1 Access BIOS
- Power on and press **F2** during boot
- Navigate to **Advanced** settings

### 2.2 CPU Configuration
```
CPU Configuration:
- Intel Turbo Boost: Enabled
- Hyper-Threading: Enabled
- CPU Power Management: Balanced
- TDP Limit: 25W (for sustained performance)
```

### 2.3 Memory Configuration
```
Memory Configuration:
- Memory Frequency: 2666 MHz
- Memory Timing: Auto
- ECC Support: Disabled (if applicable)
```

### 2.4 Storage Configuration
```
Storage Configuration:
- SATA Mode: AHCI
- NVMe Support: Enabled
- Boot Priority: NVMe SSD first
```

### 2.5 Network Configuration
```
Network Configuration:
- Onboard LAN: Enabled
- Wake on LAN: Disabled (for security)
- PXE Boot: Disabled
```

### 2.6 Security Configuration
```
Security Configuration:
- Secure Boot: Disabled (for Linux compatibility)
- TPM: Enabled
- Intel VT-x: Enabled
- Intel VT-d: Enabled
```

## Step 3: Operating System Installation

### 3.1 Download Ubuntu Server 22.04 LTS
```bash
# Download from: https://ubuntu.com/download/server
# Create bootable USB using Rufus or similar tool
# Verify checksum before installation
```

### 3.2 Boot from USB
- Insert USB drive
- Power on and press **F10** for boot menu
- Select USB drive
- Follow Ubuntu installation prompts

### 3.3 Installation Configuration
```
Installation Options:
- Language: English
- Keyboard: US
- Network: Configure static IP (recommended)
- Storage: Use entire NVMe SSD
- User: Create non-root user
- SSH: Enable for remote access
- Additional Software: None (minimal install)
```

### 3.4 Post-Installation Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install essential packages
sudo apt install -y curl wget git vim htop iotop nethogs

# Configure static IP (if not done during installation)
sudo nano /etc/netplan/00-installer-config.yaml
```

### 3.5 Network Configuration
```yaml
# /etc/netplan/00-installer-config.yaml
network:
  version: 2
  ethernets:
    eno1:
      dhcp4: false
      addresses:
        - 192.168.1.100/24
      gateway4: 192.168.1.1
      nameservers:
        addresses:
          - 8.8.8.8
          - 1.1.1.1
```

```bash
# Apply network configuration
sudo netplan apply

# Test connectivity
ping -c 4 8.8.8.8
```

## Step 4: System Optimization

### 4.1 CPU Performance Tuning
```bash
# Install CPU utilities
sudo apt install -y cpufrequtils

# Configure CPU governor
echo 'GOVERNOR="performance"' | sudo tee /etc/default/cpufrequtils

# Enable service
sudo systemctl enable cpufrequtils
sudo systemctl start cpufrequtils

# Verify CPU frequency
cat /proc/cpuinfo | grep "cpu MHz"
```

### 4.2 Memory Optimization
```bash
# Configure swap (if needed)
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# Add to fstab
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab

# Optimize memory settings
echo 'vm.swappiness=10' | sudo tee -a /etc/sysctl.conf
echo 'vm.vfs_cache_pressure=50' | sudo tee -a /etc/sysctl.conf
```

### 4.3 Storage Optimization
```bash
# Install storage utilities
sudo apt install -y smartmontools

# Check SSD health
sudo smartctl -a /dev/nvme0n1

# Enable TRIM
sudo systemctl enable fstrim.timer
sudo systemctl start fstrim.timer

# Optimize I/O scheduler
echo 'mq-deadline' | sudo tee /sys/block/nvme0n1/queue/scheduler
```

### 4.4 Network Optimization
```bash
# Optimize network settings
echo 'net.core.rmem_max = 134217728' | sudo tee -a /etc/sysctl.conf
echo 'net.core.wmem_max = 134217728' | sudo tee -a /etc/sysctl.conf
echo 'net.ipv4.tcp_rmem = 4096 87380 134217728' | sudo tee -a /etc/sysctl.conf
echo 'net.ipv4.tcp_wmem = 4096 65536 134217728' | sudo tee -a /etc/sysctl.conf

# Apply settings
sudo sysctl -p
```

## Step 5: Security Hardening

### 5.1 Firewall Configuration
```bash
# Install UFW
sudo apt install -y ufw

# Configure firewall
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 51820/udp  # WireGuard
sudo ufw allow 9050/tcp   # Tor SOCKS
sudo ufw allow 9051/tcp   # Tor Control
sudo ufw allow 53/tcp     # DNS
sudo ufw allow 53/udp     # DNS

# Enable firewall
sudo ufw enable
```

### 5.2 SSH Hardening
```bash
# Configure SSH
sudo nano /etc/ssh/sshd_config
```

```bash
# SSH Configuration
Port 2222
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
X11Forwarding no
AllowUsers yourusername
```

```bash
# Restart SSH
sudo systemctl restart ssh

# Test SSH connection
ssh -p 2222 yourusername@192.168.1.100
```

### 5.3 System Updates
```bash
# Configure automatic updates
sudo apt install -y unattended-upgrades

# Configure update settings
sudo nano /etc/apt/apt.conf.d/50unattended-upgrades
```

```bash
# Unattended Upgrades Configuration
Unattended-Upgrade::Allowed-Origins {
    "${distro_id}:${distro_codename}-security";
    "${distro_id}ESMApps:${distro_codename}-apps-security";
    "${distro_id}ESM:${distro_codename}-infra-security";
};

Unattended-Upgrade::AutoFixInterruptedDpkg "true";
Unattended-Upgrade::MinimalSteps "true";
Unattended-Upgrade::Remove-Unused-Dependencies "true";
Unattended-Upgrade::Automatic-Reboot "false";
```

## Step 6: Performance Monitoring

### 6.1 Install Monitoring Tools
```bash
# Install system monitoring
sudo apt install -y htop iotop nethogs sysstat

# Install temperature monitoring
sudo apt install -y lm-sensors

# Configure sensors
sudo sensors-detect --auto
```

### 6.2 Create Monitoring Script
```bash
# Create system monitoring script
sudo nano /usr/local/bin/system-monitor.sh
```

```bash
#!/bin/bash
# System monitoring script for NUC

echo "=== NUC System Status ==="
echo "Date: $(date)"
echo "Uptime: $(uptime)"
echo ""

echo "=== CPU Usage ==="
top -bn1 | grep "Cpu(s)"
echo ""

echo "=== Memory Usage ==="
free -h
echo ""

echo "=== Disk Usage ==="
df -h
echo ""

echo "=== Network Interfaces ==="
ip addr show
echo ""

echo "=== Temperature ==="
sensors
echo ""

echo "=== Active Connections ==="
ss -tuln
```

```bash
# Make executable
sudo chmod +x /usr/local/bin/system-monitor.sh

# Test script
/usr/local/bin/system-monitor.sh
```

### 6.3 Configure Logging
```bash
# Configure systemd journal
sudo nano /etc/systemd/journald.conf
```

```bash
# Journal Configuration
[Journal]
Storage=persistent
SystemMaxUse=1G
SystemMaxFileSize=100M
SystemMaxFiles=10
```

```bash
# Restart journal service
sudo systemctl restart systemd-journald
```

## Step 7: Haystack System Preparation

### 7.1 Install Development Tools
```bash
# Install build tools
sudo apt install -y build-essential cmake git

# Install Python development
sudo apt install -y python3 python3-pip python3-venv

# Install network tools
sudo apt install -y tcpdump wireshark-common netcat-openbsd

# Install cryptographic tools
sudo apt install -y openssl libssl-dev
```

### 7.2 Create Haystack Directory Structure
```bash
# Create project directories
sudo mkdir -p /opt/haystack/{bin,config,logs,data,scripts}
sudo chown -R $USER:$USER /opt/haystack

# Create log directories
sudo mkdir -p /var/log/haystack
sudo chown -R $USER:$USER /var/log/haystack
```

### 7.3 Configure System Limits
```bash
# Configure system limits for high-performance networking
echo '* soft nofile 65536' | sudo tee -a /etc/security/limits.conf
echo '* hard nofile 65536' | sudo tee -a /etc/security/limits.conf
echo '* soft nproc 32768' | sudo tee -a /etc/security/limits.conf
echo '* hard nproc 32768' | sudo tee -a /etc/security/limits.conf
```

## Step 8: Verification and Testing

### 8.1 System Performance Test
```bash
# CPU benchmark
sysbench cpu --cpu-max-prime=20000 run

# Memory benchmark
sysbench memory --memory-total-size=10G run

# Disk benchmark
sysbench fileio --file-total-size=1G prepare
sysbench fileio --file-total-size=1G --file-test-mode=rndrw run
sysbench fileio --file-total-size=1G cleanup
```

### 8.2 Network Performance Test
```bash
# Install iperf3
sudo apt install -y iperf3

# Test network throughput (run on another machine)
# iperf3 -s (on NUC)
# iperf3 -c 192.168.1.100 (on client)
```

### 8.3 Temperature Monitoring
```bash
# Monitor temperature under load
watch -n 1 sensors

# Run stress test
sudo apt install -y stress-ng
stress-ng --cpu 6 --timeout 60s
```

## Step 9: Backup and Recovery

### 9.1 Create System Backup
```bash
# Install backup tools
sudo apt install -y rsync

# Create backup script
sudo nano /usr/local/bin/backup-system.sh
```

```bash
#!/bin/bash
# System backup script

BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Create backup directory
sudo mkdir -p $BACKUP_DIR

# Backup system configuration
sudo tar -czf $BACKUP_DIR/system-config-$DATE.tar.gz \
    /etc /home /opt/haystack

# Backup boot partition
sudo dd if=/dev/nvme0n1p1 of=$BACKUP_DIR/boot-$DATE.img bs=4M

echo "Backup completed: $BACKUP_DIR/system-config-$DATE.tar.gz"
```

```bash
# Make executable
sudo chmod +x /usr/local/bin/backup-system.sh

# Test backup
sudo /usr/local/bin/backup-system.sh
```

## Step 10: Final Configuration

### 10.1 Set Hostname
```bash
# Set hostname
sudo hostnamectl set-hostname haystack-nuc

# Update hosts file
echo "127.0.1.1 haystack-nuc" | sudo tee -a /etc/hosts
```

### 10.2 Configure Timezone
```bash
# Set timezone
sudo timedatectl set-timezone UTC

# Enable NTP
sudo timedatectl set-ntp true
```

### 10.3 Final System Check
```bash
# Run comprehensive system check
/usr/local/bin/system-monitor.sh

# Check all services
sudo systemctl status ssh ufw

# Verify network configuration
ip addr show
ip route show
```

## Performance Expectations

### NUC10FNH Capabilities:
- **CPU:** 6 cores, 12 threads @ up to 4.7 GHz
- **Memory:** Up to 64GB DDR4-2666
- **Storage:** NVMe + SATA SSD options
- **Network:** Gigabit Ethernet + Wi-Fi 6
- **Power:** 15-25W TDP

### Haystack System Performance:
- **Concurrent Sessions:** 100+ user sessions
- **Traffic Generation:** High-volume decoy traffic
- **Real-time Monitoring:** Full packet analysis
- **Throughput:** Can saturate Gigabit Ethernet
- **Reliability:** 24/7 operation capable

## Troubleshooting

### Common Issues:
1. **Thermal Throttling:** Ensure proper cooling
2. **Memory Issues:** Check RAM configuration
3. **Network Problems:** Verify Ethernet connection
4. **Storage Performance:** Check SSD health
5. **Power Issues:** Use quality power supply

### Support Resources:
- Intel NUC Documentation
- Ubuntu Server Documentation
- Haystack Project Documentation

## Next Steps

After completing this setup:
1. Proceed to **Phase 2: Network Configuration**
2. Configure static IP and routing
3. Set up VLANs and network segmentation
4. Begin Haystack system implementation

Your NUC10FNH is now ready for advanced traffic anonymization with superior performance capabilities!
