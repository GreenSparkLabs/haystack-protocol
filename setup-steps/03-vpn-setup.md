# Phase 3: VPN Server Setup (PiVPN + WireGuard)

**Time Required**: 1-2 hours  
**Difficulty**: Intermediate  
**Steps**: 6-8

This phase covers installing and configuring PiVPN with WireGuard protocol to create a secure VPN server that allows remote access to your network.

## Prerequisites

- Completed [Phase 2: Network Configuration](../phases/02-network-config.md)
- Static IP address configured (192.168.1.100)
- SSH access to your Raspberry Pi
- Access to your router's admin panel for port forwarding

## Step 6: Install PiVPN

```bash
# Download and run PiVPN installer
curl -L https://install.pivpn.io | bash
```

**During installation, select:**
- **VPN**: WireGuard
- **User**: pi (or your username)
- **Port**: 51820 (default)
- **DNS**: Google DNS (8.8.8.8)
- **Unattended Upgrades**: Yes

## Step 7: Configure WireGuard

```bash
# Generate client configuration
pivpn add

# Follow prompts to create a client profile
# This will generate a QR code for easy mobile setup
```

### Additional WireGuard Configuration

```bash
# View all client configurations
pivpn list

# Remove a client (if needed)
pivpn remove

# View WireGuard status
sudo wg show

# View WireGuard configuration
sudo cat /etc/wireguard/wg0.conf
```

## Step 8: Set Up Port Forwarding

### Router Configuration

1. **Access Router Admin Panel:**
   - Open browser to your router's IP (usually 192.168.1.1)
   - Login with admin credentials

2. **Configure Port Forwarding:**
   - Navigate to Port Forwarding/Virtual Server
   - Add new rule:
     - **External Port**: 51820
     - **Internal IP**: 192.168.1.100
     - **Internal Port**: 51820
     - **Protocol**: UDP
     - **Description**: WireGuard VPN

3. **Save Configuration:**
   - Apply changes
   - Restart router if required

### Test VPN Connection

```bash
# Check WireGuard status
sudo wg show

# View client configurations
pivpn list

# Test VPN connectivity
pivpn -c
```

## Client Setup

### Mobile Devices (Android/iOS)

1. **Install WireGuard App:**
   - Download from Google Play Store or App Store
   - Open the app

2. **Add Configuration:**
   - Tap "+" to add new tunnel
   - Scan QR code from `pivpn add` output
   - Or import configuration file

3. **Connect:**
   - Tap the tunnel to connect
   - Verify connection status

### Desktop Clients

1. **Windows:**
   - Download WireGuard from wireguard.com
   - Import configuration file
   - Connect to tunnel

2. **macOS:**
   - Download WireGuard from Mac App Store
   - Import configuration file
   - Connect to tunnel

3. **Linux:**
   ```bash
   # Install WireGuard
   sudo apt install wireguard
   
   # Import configuration
   sudo cp client.conf /etc/wireguard/
   
   # Connect
   sudo wg-quick up client
   ```

## Advanced Configuration

### Custom DNS Settings

```bash
# Edit WireGuard configuration
sudo nano /etc/wireguard/wg0.conf

# Add custom DNS servers
PostUp = iptables -A FORWARD -i %i -j ACCEPT; iptables -A FORWARD -o %i -j ACCEPT; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
PostDown = iptables -D FORWARD -i %i -j ACCEPT; iptables -D FORWARD -o %i -j ACCEPT; iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE

# Add DNS configuration to client section
[Peer]
PublicKey = client_public_key
AllowedIPs = 10.6.0.2/32
```

### Multiple Client Management

```bash
# Add multiple clients
pivpn add client1
pivpn add client2
pivpn add client3

# List all clients
pivpn list

# Remove specific client
pivpn remove client1
```

## Security Considerations

### Firewall Configuration

```bash
# Allow WireGuard traffic
sudo ufw allow 51820/udp

# Allow SSH (if not already configured)
sudo ufw allow ssh

# Enable firewall
sudo ufw enable

# Check firewall status
sudo ufw status
```

### Client Security

- Use strong, unique client names
- Regularly rotate client keys
- Monitor active connections
- Limit client access to necessary services only

## Verification

After completing this phase, you should have:
- ✅ PiVPN installed and configured
- ✅ WireGuard server running on port 51820
- ✅ Port forwarding configured on router
- ✅ At least one client configuration created
- ✅ VPN connection working from external device

## Testing Your VPN

### From External Network

1. **Connect to VPN** using client device
2. **Check IP Address:**
   ```bash
   curl ifconfig.me
   # Should show your home IP address
   ```

3. **Test Network Access:**
   ```bash
   ping 192.168.1.100
   # Should reach your Pi
   ```

4. **Test Internet Access:**
   ```bash
   ping 8.8.8.8
   # Should work through VPN
   ```

## Troubleshooting

### Common Issues

**VPN Connection Fails**
- Check port forwarding is configured correctly
- Verify WireGuard service is running: `sudo systemctl status wg-quick@wg0`
- Check firewall allows UDP port 51820
- Test with `sudo wg show`

**Client Cannot Connect**
- Verify client configuration is correct
- Check public IP address hasn't changed
- Ensure router port forwarding is active
- Test with different client device

**Slow VPN Performance**
- Check internet connection speed
- Verify router can handle VPN traffic
- Consider using different port if ISP throttles 51820
- Monitor system resources: `htop`

**DNS Issues**
- Verify DNS servers in client configuration
- Test DNS resolution: `nslookup google.com`
- Check Pi-hole integration (if configured)

## Next Steps

Once you've completed this phase, proceed to [Phase 4: Tor Proxy and Anonymity Setup](../phases/04-tor-setup.md) to install and configure Tor for network-wide anonymity.

## Support

If you encounter issues:
1. Check PiVPN documentation: https://github.com/pivpn/pivpn
2. Verify WireGuard configuration: `sudo wg show`
3. Test port forwarding with online tools
4. Check router logs for connection attempts
