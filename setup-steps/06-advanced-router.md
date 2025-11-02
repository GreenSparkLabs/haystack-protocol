# Phase 6: Advanced Router Features (OpenWrt Alternative)

**Time Required**: 2-3 hours  
**Difficulty**: Advanced  
**Step**: 15

This phase covers installing and configuring OpenWrt firmware as an alternative router solution for advanced users who want more control over their network.

## Prerequisites

- Completed [Phase 5: DNS Privacy and Ad Blocking](../phases/05-dns-privacy.md)
- Pi-hole configured and running
- SSH access to your Raspberry Pi
- Advanced networking knowledge
- Backup of current configuration

## Step 15: Install and Configure OpenWrt Firmware

### Option A: OpenWrt as Standalone Router

```bash
# Download OpenWrt image for Raspberry Pi 4
wget https://downloads.openwrt.org/releases/23.05.2/targets/bcm27xx/bcm2711/openwrt-23.05.2-bcm27xx-bcm2711-rpi-4-ext4-factory.img.gz

# Extract image
gunzip openwrt-23.05.2-bcm27xx-bcm2711-rpi-4-ext4-factory.img.gz

# Flash to separate SD card (recommended)
# Use Raspberry Pi Imager to flash the .img file
```

### Option B: OpenWrt in Container (Advanced)

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Create OpenWrt container
sudo docker run -d --name openwrt \
  --privileged \
  --network host \
  -v /etc/localtime:/etc/localtime:ro \
  openwrtorg/rootfs:x86_64-23.05.2
```

## OpenWrt Configuration

### Initial Setup

1. **Access OpenWrt**:
   - Connect to 192.168.1.1 (default IP)
   - Login with root (no password initially)

2. **Basic Configuration**:
   ```bash
   # Set root password
   passwd
   
   # Configure network
   uci set network.lan.ipaddr='192.168.1.100'
   uci commit network
   /etc/init.d/network restart
   ```

### Install Required Packages

```bash
# Update package list
opkg update

# Install essential packages
opkg install luci-app-tor
opkg install luci-app-pihole
opkg install luci-app-wireguard
opkg install luci-app-adblock
opkg install luci-app-firewall
```

## OpenWrt Tor Configuration

### Configure Tor Service

```bash
# Edit Tor configuration
nano /etc/tor/torrc
```

Add Tor configuration:

```bash
SocksPort 192.168.1.100:9050
SocksPolicy accept 192.168.1.0/24
TransPort 9040
DNSPort 53
VirtualAddrNetwork 10.192.0.0/10
AutomapHostsOnResolve 1
```

### Configure Firewall Rules

```bash
# Configure firewall for Tor
uci add firewall rule
uci set firewall.@rule[-1].name='Allow-Tor-SOCKS'
uci set firewall.@rule[-1].src='lan'
uci set firewall.@rule[-1].dest_port='9050'
uci set firewall.@rule[-1].proto='tcp'
uci set firewall.@rule[-1].target='ACCEPT'

uci add firewall rule
uci set firewall.@rule[-1].name='Allow-Tor-DNS'
uci set firewall.@rule[-1].src='lan'
uci set firewall.@rule[-1].dest_port='53'
uci set firewall.@rule[-1].proto='udp'
uci set firewall.@rule[-1].target='ACCEPT'

uci commit firewall
/etc/init.d/firewall restart
```

## OpenWrt Pi-hole Integration

### Install Pi-hole

```bash
# Install Pi-hole dependencies
opkg install curl
opkg install sqlite3-cli

# Download and install Pi-hole
curl -sSL https://install.pi-hole.net | bash
```

### Configure Pi-hole with OpenWrt

```bash
# Edit Pi-hole configuration
nano /etc/pihole/setupVars.conf
```

Add OpenWrt-specific configuration:

```bash
PIHOLE_INTERFACE=br-lan
IPV4_ADDRESS=192.168.1.100/24
QUERY_LOGGING=true
INSTALL_WEB_SERVER=true
INSTALL_WEB_INTERFACE=true
LIGHTTPD_ENABLED=true
BLOCKING_ENABLED=true
```

## OpenWrt WireGuard Configuration

### Install WireGuard

```bash
# Install WireGuard
opkg install wireguard-tools
opkg install luci-app-wireguard
```

### Configure WireGuard Server

```bash
# Generate server keys
wg genkey | tee /etc/wireguard/server_private_key | wg pubkey > /etc/wireguard/server_public_key

# Create WireGuard configuration
nano /etc/wireguard/wg0.conf
```

Add server configuration:

```bash
[Interface]
PrivateKey = <server_private_key>
Address = 10.6.0.1/24
ListenPort = 51820
PostUp = iptables -A FORWARD -i %i -j ACCEPT; iptables -A FORWARD -o %i -j ACCEPT; iptables -t nat -A POSTROUTING -o br-lan -j MASQUERADE
PostDown = iptables -D FORWARD -i %i -j ACCEPT; iptables -D FORWARD -o %i -j ACCEPT; iptables -t nat -D POSTROUTING -o br-lan -j MASQUERADE

[Peer]
PublicKey = <client_public_key>
AllowedIPs = 10.6.0.2/32
```

## Advanced OpenWrt Features

### VLAN Configuration

```bash
# Configure VLANs
uci set network.vlan10=interface
uci set network.vlan10.ifname='eth0.10'
uci set network.vlan10.proto='static'
uci set network.vlan10.ipaddr='192.168.10.1'
uci set network.vlan10.netmask='255.255.255.0'

uci set network.vlan20=interface
uci set network.vlan20.ifname='eth0.20'
uci set network.vlan20.proto='static'
uci set network.vlan20.ipaddr='192.168.20.1'
uci set network.vlan20.netmask='255.255.255.0'

uci commit network
/etc/init.d/network restart
```

### Advanced Firewall Rules

```bash
# Configure advanced firewall rules
uci add firewall zone
uci set firewall.@zone[-1].name='vlan10'
uci set firewall.@zone[-1].input='ACCEPT'
uci set firewall.@zone[-1].output='ACCEPT'
uci set firewall.@zone[-1].forward='ACCEPT'
uci set firewall.@zone[-1].network='vlan10'

uci add firewall zone
uci set firewall.@zone[-1].name='vlan20'
uci set firewall.@zone[-1].input='ACCEPT'
uci set firewall.@zone[-1].output='ACCEPT'
uci set firewall.@zone[-1].forward='ACCEPT'
uci set firewall.@zone[-1].network='vlan20'

uci commit firewall
/etc/init.d/firewall restart
```

## OpenWrt Web Interface

### Access LuCI Interface

1. **Open browser** to `http://192.168.1.100`
2. **Login** with root credentials
3. **Navigate through sections**:
   - Network: Configure interfaces and routing
   - Wireless: Configure WiFi access points
   - Services: Configure Tor, Pi-hole, WireGuard
   - System: System settings and logs

### Configure Services via LuCI

1. **Tor Configuration**:
   - Go to Services > Tor
   - Enable SOCKS proxy
   - Configure transparent proxy
   - Set DNS proxy

2. **Pi-hole Configuration**:
   - Go to Services > Pi-hole
   - Configure block lists
   - Set upstream DNS servers
   - Enable query logging

3. **WireGuard Configuration**:
   - Go to Network > WireGuard
   - Add server configuration
   - Generate client configurations
   - Configure firewall rules

## Testing OpenWrt Configuration

### Test Tor Integration

```bash
# Test Tor SOCKS proxy
curl --socks5 192.168.1.100:9050 ifconfig.me

# Test Tor DNS
nslookup google.com 192.168.1.100

# Check Tor status
/etc/init.d/tor status
```

### Test Pi-hole Integration

```bash
# Test DNS resolution
nslookup google.com 192.168.1.100

# Test ad blocking
nslookup doubleclick.net 192.168.1.100

# Check Pi-hole status
/etc/init.d/pihole-FTL status
```

### Test WireGuard Integration

```bash
# Check WireGuard status
wg show

# Test client connectivity
ping 10.6.0.2

# Check firewall rules
iptables -L -n
```

## Advantages of OpenWrt

### Benefits

- **Full Control**: Complete control over network configuration
- **Advanced Features**: VLAN support, advanced routing, QoS
- **Package Management**: Extensive package ecosystem
- **Web Interface**: User-friendly LuCI interface
- **Customization**: Highly customizable and extensible

### Use Cases

- **Advanced Users**: Who need full network control
- **Enterprise Environments**: Requiring VLAN segmentation
- **Custom Solutions**: Needing specific network features
- **Learning**: Understanding advanced networking concepts

## Disadvantages of OpenWrt

### Limitations

- **Complexity**: More complex than standard Pi setup
- **Learning Curve**: Requires advanced networking knowledge
- **Compatibility**: Some packages may not be available
- **Maintenance**: Requires more maintenance and updates

## Verification

After completing this phase, you should have:
- ✅ OpenWrt installed and configured
- ✅ Tor integration working
- ✅ Pi-hole integration working
- ✅ WireGuard server configured
- ✅ Advanced firewall rules active
- ✅ Web interface accessible

## Troubleshooting

### Common Issues

**OpenWrt Won't Boot**
- Check SD card compatibility
- Verify image file integrity
- Try different SD card

**Services Not Starting**
- Check package installation
- Verify configuration files
- Check logs: `logread`

**Network Issues**
- Verify interface configuration
- Check firewall rules
- Test connectivity: `ping`

## Next Steps

Once you've completed this phase, proceed to [Phase 7: Security Hardening](../phases/07-security-hardening.md) to implement comprehensive security measures.

## Support

If you encounter issues:
1. Check OpenWrt documentation: https://openwrt.org/docs/
2. Verify configuration: `uci show`
3. Check logs: `logread`
4. Test connectivity: `ping` and `curl`
