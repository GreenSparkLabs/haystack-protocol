# Phase 1: Raspberry Pi 4 Hardware Setup and OS Installation

**Time Required**: 1-2 hours  
**Difficulty**: Beginner  
**Steps**: 1-3

This phase covers the initial hardware setup and operating system installation for your Raspberry Pi 4 Tor Gateway. **Note: For advanced Haystack traffic anonymization, consider upgrading to an Intel NUC for superior performance.**

## Prerequisites

### Basic Tor Gateway Setup:
- Raspberry Pi 4 (4GB+ RAM recommended) or Pi 3B+
- 8GB+ microSD card (Class 10 or better) - 32GB recommended for full setup
- Stable power supply (official Pi power adapter recommended)
- Ethernet cable for initial setup
- Computer with SD card reader

### Advanced Traffic Anonymization Setup (Recommended):
- Raspberry Pi 4 (8GB RAM) - **Minimum for cached pattern system**
- 64GB+ Class 10 microSD card (SanDisk Extreme recommended)
- Quality power supply (5V/3A USB-C)
- Gigabit Ethernet connection
- Active cooling solution (heatsink + fan)
- External USB 3.0 SSD (for pattern database and heavy logging)
- UPS backup power (recommended for 24/7 operation)

### Advanced Traffic Anonymization System Requirements:
- **CPU:** 4-core ARM Cortex-A72 (Pi 4) - Handles cached patterns efficiently
- **Memory:** 8GB RAM required for pattern database and continuous background traffic
- **Storage:** 64GB+ for pattern database (100-500 realistic patterns)
- **Network:** Gigabit Ethernet for high-volume background traffic
- **Performance:** Optimized for 90% cached + 10% random approach
- **External Storage:** USB 3.0 SSD recommended for packet capture and logging
- **Scalability:** Supports 20-50 concurrent users with cached patterns

### Benefits of Advanced Traffic Anonymization on Pi 4:
- **Efficiency:** Cached patterns reduce CPU overhead by 60-80% compared to pure random generation
- **Memory Optimization:** Pattern database uses ~2-4GB RAM for 500 realistic patterns
- **Network Performance:** Background traffic (1-5 requests every 30-120s) maintains constant noise
- **Traffic Analysis Resistance:** 90% cached + 10% random approach provides superior anonymization
- **Resource Management:** Intelligent throttling prevents system overload
- **Cost Effective:** Pi 4 provides excellent performance for the advanced approach

## Step 1: Flash Raspberry Pi OS

1. Download **Raspberry Pi Imager** from the official website
2. Insert your microSD card into your computer
3. Open Raspberry Pi Imager and select:
   - **OS**: Raspberry Pi OS (64-bit) - Full version
   - **Storage**: Your microSD card
4. Click the gear icon to configure:
   - ✅ Enable SSH (Use password authentication)
   - ✅ Set username and password
   - ✅ Configure WiFi (optional for initial setup)
   - ✅ Set locale settings
5. Click **Write** and wait for completion

## Step 2: Initial Boot and SSH Setup

1. Insert the SD card into your Raspberry Pi
2. Connect Ethernet cable to your router
3. Power on the Pi and wait 2-3 minutes for first boot
4. Find your Pi's IP address:
   - Check your router's admin panel, or
   - Use `nmap -sn 192.168.1.0/24` from another computer
5. SSH into your Pi:
   ```bash
   ssh pi@<PI_IP_ADDRESS>
   ```

## Step 3: System Updates and Basic Configuration

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Set timezone
sudo timedatectl set-timezone America/New_York  # Adjust as needed

# Set locale
sudo dpkg-reconfigure locales

# Reboot to apply changes
sudo reboot
```

## Verification

After completing this phase, you should have:
- ✅ Raspberry Pi OS installed and running
- ✅ SSH access working
- ✅ System updated to latest packages
- ✅ Timezone and locale configured

## Next Steps

Once you've completed this phase, proceed to [Phase 2: Network Configuration](../phases/02-network-config.md) to set up your network interfaces and static IP address.

## Troubleshooting

### Common Issues

**SSH Connection Refused**
- Ensure SSH is enabled in Raspberry Pi Imager
- Check that the Pi is connected to your network
- Verify the IP address is correct

**Cannot Find Pi on Network**
- Wait 2-3 minutes for first boot to complete
- Check Ethernet cable connection
- Try using your router's admin panel to find connected devices

**System Update Fails**
- Check internet connection
- Ensure system time is correct
- Try running `sudo apt update` first, then `sudo apt upgrade`

## Support

If you encounter issues:
1. Check the [Raspberry Pi Documentation](https://www.raspberrypi.org/documentation/)
2. Visit the [Raspberry Pi Forums](https://www.raspberrypi.org/forums/)
3. Review the troubleshooting section above
