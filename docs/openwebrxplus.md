# OpenWebRX+ on Unraid

[← All apps](../README.md) · [Template](../templates/openwebrxplus.xml)

OpenWebRX+ is a browser-based, multi-user software-defined radio receiver. This template uses the upstream `slechev/openwebrxplus-softmbe` image without rebuilding it.

## Features

- Live spectrum and waterfall, browser audio, tuning, scanning, bookmarks, and recording
- AM, FM, SSB, CW, and other analog modes
- Digital decoders supported by OpenWebRX+
- SoftMBE support for DMR, D-Star, YSF, NXDN, FreeDV, and DRM
- Multiple SDR families through native drivers and SoapySDR

## Defaults & first run

- **Image:** `slechev/openwebrxplus-softmbe:latest`
- **Web interface:** host `8073` → container `8073`
- **Configuration:** `/mnt/user/appdata/openwebrxplus/etc` → `/etc/openwebrx`
- **Application data:** `/mnt/user/appdata/openwebrxplus/var` → `/var/lib/openwebrx`
- **USB access:** `/dev/bus/usb`
- **Temporary files:** in-memory `/tmp` tmpfs
- **Network:** bridge; privileged mode disabled

Set an administrator password during installation. The container creates the configured administrator account on first start if it does not already exist. Configure the receiver for your SDR hardware.

## Hardware & security

A physical SDR normally cannot be opened by two containers at once. Stop any ADS-B, radio, or feeder container using that dongle, or assign a second SDR to OpenWebRX+.

The default mapping exposes the complete `/dev/bus/usb` tree because USB bus/device numbers can change after reconnection or reboot. This is broader than mapping one stable device path. A network SDR may not need USB access; review the mapping for your setup.

Keep the receiver on a trusted LAN or VPN unless you intentionally configure accounts, HTTPS, and a hardened reverse proxy for public multi-user use.

## Support & source

- [Template issues](https://github.com/imzenreally/unraid-community-apps/issues)
- [OpenWebRX+ source](https://github.com/luarvique/openwebrx)
- [Container image builder](https://github.com/0xAF/openwebrxplus-docker-builder)
- [Docker Hub image](https://hub.docker.com/r/slechev/openwebrxplus-softmbe)

OpenWebRX+, SoftMBE, and the container image retain their respective upstream licenses. See the upstream projects for complete licensing and corresponding source.
