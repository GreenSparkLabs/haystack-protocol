# Phase 2: Network Configuration

**Time Required**: 30 minutes  
**Difficulty**: Beginner  
**Steps**: 4-5

This phase covers configuring your network interfaces and setting up a static IP address for reliable network access.

## Prerequisites

- Completed [Phase 1: Hardware Setup](../phases/01-hardware-setup.md)
- SSH access to your Raspberry Pi
- Access to your router's admin panel

## Step 4: Configure Static IP Address

1. Edit network configuration:
   ```bash
   sudo nano /etc/dhcpcd.conf
   ```

2. Add the following at the end (adjust for your network):
   ```bash
   # Static IP configuration
   interface eth0
   static ip_address=192.168.1.100/24
   static routers=192.168.1.1
   static domain_name_servers=8.8.8.8 1.1.1.1
   ```

3. Reserve this IP in your router's admin panel
4. Reboot to apply changes:
   ```bash
   sudo reboot
   ```

## Step 5: Configure Optional WiFi Adapter

If using a USB WiFi adapter:

```bash
# Install WiFi utilities
sudo apt install wpasupplicant wireless-tools -y

# Configure WiFi
sudo nano /etc/wpa_supplicant/wpa_supplicant.conf
```

Add your network configuration:
```bash
network={
    ssid="YOUR_WIFI_NAME"
    psk="YOUR_WIFI_PASSWORD"
}
```

## Network Configuration Details

### Static IP Settings Explained

- **`interface eth0`**: Specifies the Ethernet interface
- **`static ip_address=192.168.1.100/24`**: Sets static IP and subnet mask
- **`static routers=192.168.1.1`**: Sets your router's IP as gateway
- **`static domain_name_servers=8.8.8.8 1.1.1.1`**: Sets DNS servers

### Router Configuration

You'll need to reserve the IP address `192.168.1.100` in your router's admin panel to prevent conflicts.

## Verification

After completing this phase, you should have:
- ✅ Static IP address configured (192.168.1.100)
- ✅ IP address reserved in router
- ✅ Optional WiFi adapter configured
- ✅ Reliable network connectivity

## Testing Network Configuration

```bash
# Check IP configuration
ip addr show

# Test connectivity
ping -c 4 8.8.8.8

# Check DNS resolution
nslookup google.com
```

## Next Steps

Once you've completed this phase, proceed to [Phase 3: VPN Server Setup](../phases/03-vpn-setup.md) to install and configure PiVPN with WireGuard.

## Troubleshooting

### Common Issues

**Cannot Access Router Admin Panel**
- Check your router's IP address: `ip route | grep default`
- Try common router IPs: 192.168.1.1, 192.168.0.1, 10.0.0.1

**IP Address Conflict**
- Ensure the IP is reserved in your router
- Check for other devices using the same IP
- Try a different IP address (e.g., 192.168.1.101)

**WiFi Not Connecting**
- Check WiFi credentials in wpa_supplicant.conf
- Verify WiFi adapter is recognized: `iwconfig`
- Check WiFi status: `sudo systemctl status wpa_supplicant`

## Support

If you encounter issues:
1. Check your router's documentation
2. Verify network settings with `ip addr show`
3. Test connectivity with `ping` commands
