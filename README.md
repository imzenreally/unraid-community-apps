# Unraid Community Apps

Self-hosted apps for Unraid, with sensible defaults and clear setup notes. Maintained by [imzenreally](https://github.com/imzenreally).

[![Validate templates](https://github.com/imzenreally/unraid-community-apps/actions/workflows/validate.yml/badge.svg)](https://github.com/imzenreally/unraid-community-apps/actions/workflows/validate.yml)
[![Sable release check](https://github.com/imzenreally/unraid-community-apps/actions/workflows/check-sable-updates.yml/badge.svg)](https://github.com/imzenreally/unraid-community-apps/actions/workflows/check-sable-updates.yml)

## The apps

### Sable

<img src="assets/sable.png" alt="Sable logo" width="72" height="72">

**A modern Matrix chat client, served from your own Unraid box.**

Runs the official upstream image with its bundled configuration. No required appdata mount or setup commands; choose your homeserver at sign-in. This is a client—not a Matrix homeserver. Use an HTTPS reverse proxy for normal encrypted-client use.

- **Default port:** `8076` → `8080`
- **Image:** `git.sable.moe/sableclient/sable-next:26.12.3`
- **Packaging:** unofficial community template; unmodified upstream image
- [Setup & privacy notes](docs/sable.md) · [Template](templates/sable.xml) · [Upstream](https://git.sable.moe/SableClient/sable-next)

### OpenWebRX+

<img src="assets/openwebrxplus.png" alt="OpenWebRX+ logo" width="72" height="72">

**Turn an SDR into a browser-based radio receiver.**

Live spectrum and waterfall, browser audio, tuning, scanning, recording, and analog/digital decoding with the upstream SoftMBE-enabled image. Requires a compatible local or network SDR; local USB access is broader than the other templates here.

- **Default port:** `8073` → `8073`
- **Image:** `slechev/openwebrxplus-softmbe:latest`
- **First run:** set an administrator password and assign your SDR
- [Setup & hardware notes](docs/openwebrxplus.md) · [Template](templates/openwebrxplus.xml) · [Upstream](https://github.com/luarvique/openwebrx)

### World Monitor AIO

**A self-hosted global intelligence dashboard—in one container.**

Packages the World Monitor frontend, local API, private Valkey cache, optional AIS relay, and scheduled data seeders. No API keys are required to start; optional integrations are available in Advanced settings.

- **Default port:** `3300` → `8080`
- **Image:** `ghcr.io/imzenreally/worldmonitor-unraid-aio:beta`
- **Status:** beta, unofficial AIO package
- **Important:** no built-in user authentication; keep it LAN/VPN-only or protect it with an authenticated reverse proxy
- [Setup & security notes](docs/worldmonitor-aio.md) · [Template](templates/worldmonitor-aio.xml) · [AIO source](https://github.com/imzenreally/worldmonitor-unraid-aio)

![World Monitor dashboard](assets/worldmonitor-dashboard.png)

## Install on Unraid

If the app is available in **Apps / Community Applications**, install its matching listing and review the settings before applying. Publishing a template in this repository does not by itself mean it has been accepted into the Community Applications catalog.

For a template that is not yet listed:

1. Download its XML from the links above using GitHub's **Raw** button.
2. Copy it into `/boot/config/plugins/dockerMan/templates-user/` on your Unraid server with a `my-` filename, such as `my-sable.xml`.
3. Open **Docker → Add Container**, select the template, review ports and any hardware or path mappings, then apply.
4. Follow the app's setup guide before exposing it beyond your trusted network.

Host ports are configurable. Do not overwrite an existing user template unless you intend to replace its saved settings.

## Updates

Unraid handles installed container updates through its normal Docker controls. Version-pinned templates, such as Sable, need a reviewed template/image-tag change to move to a newer release; they do not follow `latest` automatically.

The [weekly Sable checker](https://github.com/imzenreally/unraid-community-apps/actions/workflows/check-sable-updates.yml) runs on **Mondays at 17:23 UTC** and can also be run manually. It compares this repository's Sable version with official stable releases—not your installed container. It does **not** edit templates or deploy upgrades. A newer release flags the workflow for attention; notifications depend on your GitHub Actions settings.

[Checker details and manual commands](docs/sable.md#weekly-release-check). Other apps are not monitored by this checker.

## Support

- **Template settings or installation problems:** [open an issue here](https://github.com/imzenreally/unraid-community-apps/issues).
- **World Monitor AIO packaging/runtime problems:** [AIO repository issues](https://github.com/imzenreally/worldmonitor-unraid-aio/issues).
- **Application bugs:** use the upstream project linked in the app's guide.

Include the app name, Unraid version, image tag, relevant settings, and redacted logs. **Do not post passwords, API keys, session tokens, or Matrix recovery keys.**

## Validation

Requires Python 3.9 or newer; no additional packages are needed.

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
```

GitHub Actions validates the templates and runs the tests on pushes to `main` and pull requests.

## License & attribution

Template metadata and maintenance scripts are [MIT licensed](LICENSE). Applications, container images, and artwork retain their own upstream licenses. These are community-maintained templates, not upstream endorsements. See each app's guide for source and attribution links.
