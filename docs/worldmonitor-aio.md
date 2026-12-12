# World Monitor AIO on Unraid

[← All apps](../README.md) · [Template](../templates/worldmonitor-aio.xml) · [AIO source](https://github.com/imzenreally/worldmonitor-unraid-aio)

An unofficial, all-in-one Unraid package for [World Monitor](https://github.com/koala73/worldmonitor), a real-time global intelligence dashboard.

![World Monitor dashboard](../assets/worldmonitor-dashboard.png)

## What's included

- World Monitor frontend and local Node API
- Authenticated Valkey cache
- Loopback-only Redis-compatible REST adapter
- Optional loopback-only AIS relay
- Scheduled data seeders

Only the dashboard HTTP port is published. No privileged mode, host networking, Docker socket, or host devices are required. Storage access is limited to the dedicated appdata mapping.

## Defaults & beta status

- **Image:** `ghcr.io/imzenreally/worldmonitor-unraid-aio:beta`
- **Web interface:** host `3300` → container `8080`
- **Appdata:** `/mnt/user/appdata/worldmonitor-aio` → `/config`
- **Network:** bridge
- **Status:** beta, unofficial AIO package

The package has passed manual runtime testing. The appdata directory contains generated internal credentials, Valkey data, and seeder state. No API key is required to start; optional integrations are available as masked Advanced variables.

## Security

**World Monitor does not provide built-in user authentication.** Keep it on a trusted LAN or VPN unless protected by an authenticated reverse proxy. Do not expose its HTTP port directly to the public internet.

## Installation, integrations & support

- [Complete installation and operations guide](https://github.com/imzenreally/worldmonitor-unraid-aio/blob/main/docs/UNRAID.md)
- [Getting third-party API keys](https://github.com/imzenreally/worldmonitor-unraid-aio/blob/main/docs/UNRAID_API_KEYS.md)
- [Packaging/runtime issues](https://github.com/imzenreally/worldmonitor-unraid-aio/issues)
- [Template issues](https://github.com/imzenreally/unraid-community-apps/issues)

World Monitor and the derivative AIO image are distributed under AGPL-3.0-only. Complete corresponding source, build workflow, tests, and security notes are available in the linked projects.
