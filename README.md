# imzenreally Unraid Community Applications

Community Applications templates maintained by [imzenreally](https://github.com/imzenreally).

## Available applications

- [OpenWebRX+](#openwebrx)
- [World Monitor AIO](#world-monitor-aio)
- [Sable](#sable)

## OpenWebRX+

**OpenWebRX+** is an actively maintained, browser-based, multi-user software-defined radio receiver. The template packages the upstream [`slechev/openwebrxplus-softmbe`](https://hub.docker.com/r/slechev/openwebrxplus-softmbe) image without rebuilding it.

Features include:

- Live spectrum and waterfall in a modern browser
- Browser audio, tuning, scanning, bookmarks, and recording
- AM, FM, SSB, CW, and other analog modes
- Digital decoders supported by OpenWebRX+
- SoftMBE digital voice support for DMR, D-Star, YSF, NXDN, FreeDV, and DRM
- Support for multiple SDR families through native drivers and SoapySDR

### OpenWebRX+ defaults

| Setting | Default |
|---|---|
| Container image | `slechev/openwebrxplus-softmbe:latest` |
| Web interface | Host port `8073` to container port `8073` |
| Configuration | `/mnt/user/appdata/openwebrxplus/etc` to `/etc/openwebrx` |
| Application data | `/mnt/user/appdata/openwebrxplus/var` to `/var/lib/openwebrx` |
| USB access | `/dev/bus/usb` |
| Temporary files | In-memory `/tmp` tmpfs |
| Privileged mode | Disabled |
| Network mode | Bridge |

The installer requires an administrator password. The container creates the configured administrator account on first start if it does not already exist.

### OpenWebRX+ hardware and security notes

A physical SDR normally cannot be opened by two containers at once. Stop any ADS-B, radio, or feeder container using the dongle before assigning it to OpenWebRX+, or connect a second SDR dedicated to OpenWebRX+.

The default template passes the complete `/dev/bus/usb` tree because USB bus and device numbers can change after reconnection or reboot. This is broader than mapping one stable device path. Network SDRs may not need the USB mapping.

Keep the receiver on a trusted LAN or VPN unless you intentionally configure accounts, HTTPS, and a hardened reverse proxy for public multi-user access.

Template support: [repository issues](https://github.com/imzenreally/unraid-community-apps/issues)

Upstream resources:

- [OpenWebRX+ source](https://github.com/luarvique/openwebrx)
- [Container image builder](https://github.com/0xAF/openwebrxplus-docker-builder)
- [Docker Hub image](https://hub.docker.com/r/slechev/openwebrxplus-softmbe)

## World Monitor AIO

**World Monitor AIO** is an unofficial, all-in-one Unraid package for [World Monitor](https://github.com/koala73/worldmonitor), a real-time global intelligence dashboard.

The container includes:

- World Monitor frontend
- Local Node API
- Authenticated Valkey cache
- Loopback-only Redis-compatible REST adapter
- Optional loopback-only AIS relay
- Scheduled data seeders

Only the dashboard HTTP port is published. It does not require privileged mode, host networking, the Docker socket, host devices, or access to Unraid storage outside its dedicated appdata directory.

![World Monitor dashboard](assets/worldmonitor-dashboard.png)

### Beta status

This listing has passed manual runtime testing and has been submitted to Community Applications for review. The beta image is published at:

```text
ghcr.io/imzenreally/worldmonitor-unraid-aio:beta
```

Complete source, build workflow, tests, security notes, and the manual installation guide:

- [World Monitor AIO source](https://github.com/imzenreally/worldmonitor-unraid-aio)
- [Unraid installation and operations guide](https://github.com/imzenreally/worldmonitor-unraid-aio/blob/main/docs/UNRAID.md)
- [Getting third-party API keys](https://github.com/imzenreally/worldmonitor-unraid-aio/blob/main/docs/UNRAID_API_KEYS.md)
- [Packaging support](https://github.com/imzenreally/worldmonitor-unraid-aio/issues)

### Important security note

World Monitor does not provide built-in user authentication. Keep it accessible only on a trusted LAN or VPN unless it is protected by an authenticated reverse proxy. Do not expose its HTTP port directly to the public internet.

### Persistent data

The template maps one dedicated appdata directory to `/config`. It contains generated internal credentials, Valkey data, and seeder state. No API key is required to start; optional integrations are available as masked Advanced variables.

## Sable

**[Sable](https://git.sable.moe/SableClient/sable-next)** is a browser-based Matrix chat client. This is an **unofficial community-maintained Unraid template**, not an official Sable release or endorsement. It runs the unmodified upstream container; it does not install a Matrix homeserver.

### Sable defaults

| Setting | Default |
|---|---|
| Container image | `git.sable.moe/sableclient/sable-next:26.12.3` |
| Web interface | Host port `8076` to container port `8080` (TCP) |
| Network mode | Bridge |
| Configuration | Upstream `/app/config.json`, already bundled in the image |
| Required appdata / file mounts | None |
| Privileged mode, devices, Docker socket | Not used |
| Hardening | All Linux capabilities dropped; no-new-privileges enabled |

Install the template with its defaults; no SSH, configuration-file creation, or image rebuild is needed. Change the host port if `8076` is occupied. The WebUI button opens the HTTP page for an initial availability check. At sign-in, use **Account provider** to select your Matrix homeserver. The upstream default is `matrix.org`; this template does not force a private server.

### HTTPS, sessions, and external services

For normal use, serve Sable through an **HTTPS reverse proxy with a browser-trusted certificate**. Point the proxy at this container's HTTP service on host port `8076` (or container port `8080` when the proxy shares its Docker network), preserve the upstream response headers, and browse the HTTPS address. A plain LAN HTTP address is not a secure browser context and is insufficient for full encrypted-client functionality. Do not expose the HTTP port directly to the internet.

Sable is a web client, not server-side chat storage. Client sessions and cryptographic state live in the browser profile; Matrix account data is handled by your homeserver. Protect your browser profile and set up Matrix key backup/recovery before clearing site data or changing browsers. Container appdata is not a backup of browser encryption keys.

The bundled upstream configuration retains its external push, URL-embed, and GIF services. Self-hosting this frontend does **not** make those services local or disable their outbound requests. Review the upstream configuration and your homeserver's privacy policies before use. Login and end-to-end encrypted messaging have not been acceptance-tested for this template.

### Optional advanced configuration

Most users should leave the bundled configuration in place and choose their homeserver at sign-in. If you need different service endpoints or deployment policy, first obtain the `config.json` matching your image release from the [upstream source](https://git.sable.moe/SableClient/sable-next), edit it, and create a real JSON file on the host. Only then add an Advanced Unraid **Path** mapping from that existing file to `/app/config.json` in **read-only** mode. Do not map an empty directory over `/app`, and do not map a nonexistent host file: Docker may create a directory instead and break startup. No such mapping is included or required by this template. Maintain your custom file across upgrades.

### Sable support and licensing

- [Template support](https://github.com/imzenreally/unraid-community-apps/issues)
- [Upstream source and documentation](https://git.sable.moe/SableClient/sable-next)
- [Upstream releases](https://git.sable.moe/SableClient/sable-next/releases)
- [Upstream license](https://git.sable.moe/SableClient/sable-next/src/branch/main/LICENSE): AGPL-3.0-or-later (with the upstream additional Apple App Store permission)
- [Upstream trademarks and logo policy](https://git.sable.moe/SableClient/sable-next/src/branch/main/TRADEMARKS.md): the Sable logo is CC0-1.0. [`assets/sable.png`](assets/sable.png) is an unmodified copy of the [upstream logo](https://app.sable.moe/icons/logo-192x192.png), used under CC0-1.0; its inclusion does not imply endorsement.

### Weekly Sable release check

GitHub Actions checks **Sable only** on Mondays at **17:23 UTC**, on pushes affecting the relevant checker/template/workflow files, and via manual **Run workflow** dispatch. It uses read-only permissions and needs no GitHub secrets.

The checker paginates the official Forgejo releases, ignores drafts, prereleases, and nightly releases, and compares stable versions numerically against the explicit image tag in `templates/sable.xml`. It writes JSON to stdout and a GitHub Actions job summary. It never commits changes, deploys containers, or automatically upgrades the template or your installation.

```bash
python3 scripts/check_sable_updates.py
python3 scripts/check_sable_updates.py --fail-on-update
```

The workflow uses `--fail-on-update`: a newer stable release deliberately exits **10**, marking the run unsuccessful so it is eligible for GitHub Actions failure notifications according to your notification settings. Network/API failures exit **1** instead. Without `--fail-on-update`, finding an update reports it without an unsuccessful exit. This checks the upstream stable **release version**, not Docker manifest publication or runtime compatibility; review and test the image before manually changing the template tag. Other applications in this repository are not monitored by this checker.

## Validation

Run the repository validator before committing:

```bash
python3 scripts/validate.py
```

GitHub Actions runs the same validation on every push and pull request.

## License

The template metadata in this repository is MIT licensed. OpenWebRX+, SoftMBE, World Monitor, Sable, and the packaged container images retain their respective upstream licenses. World Monitor and its derivative AIO image are distributed under AGPL-3.0-only. Sable is AGPL-3.0-or-later, with its upstream additional permission noted above; its logo is CC0-1.0. Corresponding source is linked in each application section.
