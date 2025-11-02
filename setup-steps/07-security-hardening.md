# Phase 7: Security Hardening

**Time Required**: 1-2 hours  
**Difficulty**: Intermediate  
**Steps**: 16-19

This phase covers implementing comprehensive security measures to protect your Tor Gateway from unauthorized access and attacks.

## Prerequisites

- Completed [Phase 6: Advanced Router Features](../phases/06-advanced-router.md)
- All core services running (Tor, PiVPN, Pi-hole)
- SSH access to your Raspberry Pi
- Understanding of basic security concepts

## Step 16: Configure Firewall (UFW)

```bash
# Install UFW
sudo apt install ufw -y

# Reset UFW to defaults
sudo ufw --force reset

# Set default policies
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Allow SSH (be careful with this!)
sudo ufw allow ssh

# Allow essential services
sudo ufw allow 80/tcp    # Pi-hole web interface
sudo ufw allow 53/tcp    # DNS
sudo ufw allow 53/udp    # DNS
sudo ufw allow 51820/udp # WireGuard VPN
sudo ufw allow 9050/tcp  # Tor SOCKS proxy
sudo ufw allow 9040/tcp  # Tor transparent proxy

# Allow local network access
sudo ufw allow from 192.168.1.0/24
sudo ufw allow from 192.168.4.0/24

# Enable firewall
sudo ufw enable

# Check status
sudo ufw status verbose
```

## Step 17: SSH Security Hardening

### Disable Password Authentication

```bash
# Edit SSH configuration
sudo nano /etc/ssh/sshd_config
```

Add/modify these settings:

```bash
# SSH Security Settings
Port 22
Protocol 2
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
AuthorizedKeysFile .ssh/authorized_keys
PermitEmptyPasswords no
MaxAuthTries 3
ClientAliveInterval 300
ClientAliveCountMax 2
X11Forwarding no
AllowUsers pi
```

### Restart SSH Service

```bash
# Restart SSH service
sudo systemctl restart ssh

# Check SSH status
sudo systemctl status ssh
```

## Step 18: Set Up SSH Key Authentication

### Generate SSH Key Pair (on your computer)

```bash
# Generate SSH key pair
ssh-keygen -t rsa -b 4096 -C "your_email@example.com"

# Copy public key to Pi
ssh-copy-id pi@192.168.1.100
```

### Alternative: Manual Key Setup

```bash
# On your computer, copy public key
cat ~/.ssh/id_rsa.pub

# On Pi, add to authorized_keys
mkdir -p ~/.ssh
nano ~/.ssh/authorized_keys
# Paste your public key here

# Set correct permissions
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
```

### Test SSH Key Authentication

```bash
# Test SSH connection
ssh pi@192.168.1.100

# Should connect without password prompt
```

## Step 19: Implement MAC Address Spoofing

### Install MAC Address Spoofing Tools

```bash
# Install macchanger
sudo apt install macchanger -y

# Install network-manager (if not already installed)
sudo apt install network-manager -y
```

### Configure MAC Address Spoofing

```bash
# Create MAC spoofing script
sudo nano /usr/local/bin/mac-spoof.sh
```

Add MAC spoofing script:

```bash
#!/bin/bash
# MAC address spoofing script

# Generate random MAC address
RANDOM_MAC=$(openssl rand -hex 6 | sed 's/\(..\)/\1:/g; s/.$//')

# Spoof MAC address for eth0
sudo ip link set dev eth0 down
sudo ip link set dev eth0 address $RANDOM_MAC
sudo ip link set dev eth0 up

# Spoof MAC address for wlan0 (if exists)
if ip link show wlan0 > /dev/null 2>&1; then
    RANDOM_MAC_WLAN=$(openssl rand -hex 6 | sed 's/\(..\)/\1:/g; s/.$//')
    sudo ip link set dev wlan0 down
    sudo ip link set dev wlan0 address $RANDOM_MAC_WLAN
    sudo ip link set dev wlan0 up
fi

echo "MAC addresses spoofed:"
echo "eth0: $(ip link show eth0 | grep -o -E '([[:xdigit:]]{1,2}:){5}[[:xdigit:]]{1,2}')"
if ip link show wlan0 > /dev/null 2>&1; then
    echo "wlan0: $(ip link show wlan0 | grep -o -E '([[:xdigit:]]{1,2}:){5}[[:xdigit:]]{1,2}')"
fi
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/mac-spoof.sh
```

### Set Up Automatic MAC Spoofing

```bash
# Create systemd service for MAC spoofing
sudo nano /etc/systemd/system/mac-spoof.service
```

Add service configuration:

```ini
[Unit]
Description=MAC Address Spoofing
After=network.target

[Service]
Type=oneshot
ExecStart=/usr/local/bin/mac-spoof.sh
RemainAfterExit=yes

[Install]
WantedBy=multi-user.target
```

Enable service:

```bash
# Enable MAC spoofing service
sudo systemctl enable mac-spoof.service
sudo systemctl start mac-spoof.service

# Check status
sudo systemctl status mac-spoof.service
```

## Additional Security Measures

### Disable Unnecessary Services

```bash
# Disable unnecessary services
sudo systemctl disable bluetooth
sudo systemctl disable avahi-daemon
sudo systemctl disable cups
sudo systemctl disable cups-browsed

# Stop services if running
sudo systemctl stop bluetooth
sudo systemctl stop avahi-daemon
sudo systemctl stop cups
sudo systemctl stop cups-browsed
```

### Configure Automatic Updates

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
```

### Set Up Log Monitoring

```bash
# Install log monitoring tools
sudo apt install logwatch -y

# Configure logwatch
sudo nano /etc/logwatch/conf/logwatch.conf
```

Add configuration:

```bash
MailTo = root
MailFrom = logwatch@192.168.1.100
Print = No
Save = /var/log/logwatch
Range = yesterday
Detail = Med
Service = All
Format = text
Encode = none
```

## Security Testing

### Test Firewall Configuration

```bash
# Test firewall rules
sudo ufw status verbose

# Test port accessibility
nmap -p 22,53,80,51820,9050 192.168.1.100

# Test SSH access
ssh pi@192.168.1.100
```

### Test MAC Address Spoofing

```bash
# Check current MAC addresses
ip link show eth0 | grep -o -E '([[:xdigit:]]{1,2}:){5}[[:xdigit:]]{1,2}'
ip link show wlan0 | grep -o -E '([[:xdigit:]]{1,2}:){5}[[:xdigit:]]{1,2}'

# Run MAC spoofing script
sudo /usr/local/bin/mac-spoof.sh

# Verify MAC addresses changed
ip link show eth0 | grep -o -E '([[:xdigit:]]{1,2}:){5}[[:xdigit:]]{1,2}'
```

### Test SSH Security

```bash
# Test SSH key authentication
ssh pi@192.168.1.100

# Test password authentication (should fail)
ssh -o PreferredAuthentications=password pi@192.168.1.100
```

## Security Monitoring

### Create Security Monitoring Script

```bash
# Create security monitoring script
sudo nano /usr/local/bin/security-monitor.sh
```

Add monitoring script:

```bash
#!/bin/bash
# Security monitoring script

echo "=== Security Status Report ==="
echo "Date: $(date)"
echo ""

# Check firewall status
echo "Firewall Status:"
sudo ufw status
echo ""

# Check SSH status
echo "SSH Status:"
sudo systemctl status ssh --no-pager
echo ""

# Check failed login attempts
echo "Failed Login Attempts:"
sudo grep "Failed password" /var/log/auth.log | tail -10
echo ""

# Check MAC addresses
echo "Current MAC Addresses:"
ip link show eth0 | grep -o -E '([[:xdigit:]]{1,2}:){5}[[:xdigit:]]{1,2}'
if ip link show wlan0 > /dev/null 2>&1; then
    ip link show wlan0 | grep -o -E '([[:xdigit:]]{1,2}:){5}[[:xdigit:]]{1,2}'
fi
echo ""

# Check system updates
echo "Available Updates:"
apt list --upgradable 2>/dev/null | wc -l
echo ""

# Check disk space
echo "Disk Usage:"
df -h /
echo ""

echo "=== Security Report Complete ==="
```

Make executable:

```bash
sudo chmod +x /usr/local/bin/security-monitor.sh
```

### Set Up Security Monitoring Cron Job

```bash
# Add security monitoring to crontab
sudo crontab -e
```

Add monitoring cron job:

```bash
# Run security monitoring daily at 6 AM
0 6 * * * /usr/local/bin/security-monitor.sh >> /var/log/security-monitor.log 2>&1
```

## Verification

After completing this phase, you should have:
- ✅ UFW firewall configured and active
- ✅ SSH password authentication disabled
- ✅ SSH key authentication working
- ✅ MAC address spoofing enabled
- ✅ Unnecessary services disabled
- ✅ Automatic updates configured
- ✅ Security monitoring active

## Troubleshooting

### Common Issues

**SSH Connection Refused After Key Setup**
- Check SSH configuration: `sudo nano /etc/ssh/sshd_config`
- Verify key permissions: `chmod 600 ~/.ssh/authorized_keys`
- Check SSH service: `sudo systemctl status ssh`

**Firewall Blocking Legitimate Traffic**
- Check UFW status: `sudo ufw status verbose`
- Add necessary rules: `sudo ufw allow <port>/<protocol>`
- Check logs: `sudo ufw status numbered`

**MAC Spoofing Not Working**
- Check script permissions: `ls -la /usr/local/bin/mac-spoof.sh`
- Verify service status: `sudo systemctl status mac-spoof.service`
- Check network interface names: `ip link show`

## Next Steps

Once you've completed this phase, proceed to [Phase 8: Intrusion Detection and Monitoring](../phases/08-intrusion-detection.md) to implement advanced security monitoring and intrusion detection.

## Support

If you encounter issues:
1. Check firewall status: `sudo ufw status verbose`
2. Verify SSH configuration: `sudo sshd -T`
3. Check service status: `sudo systemctl status <service>`
4. Review logs: `sudo journalctl -u <service> -f`
