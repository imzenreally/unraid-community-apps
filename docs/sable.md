# Sable on Unraid

[← All apps](../README.md) · [Template](../templates/sable.xml) · [Upstream project](https://git.sable.moe/SableClient/sable-next)

Sable is a browser-based Matrix chat client. This is an **unofficial community-maintained Unraid template**, not an official Sable release or endorsement. It runs the unmodified upstream container and does not install a Matrix homeserver.

## Defaults & first run

- **Image:** `git.sable.moe/sableclient/sable-next:26.12.3`
- **Web interface:** host port `8076` → container port `8080` (TCP)
- **Network:** bridge
- **Configuration:** upstream `/app/config.json`, bundled in the image
- **Required appdata or file mounts:** none
- **Security:** privileged mode disabled; no devices or Docker socket; all Linux capabilities dropped; no-new-privileges enabled

Install with the defaults; no SSH, configuration-file creation, or image rebuild is needed. Change the host port if `8076` is occupied. The WebUI button opens HTTP for an initial availability check. At sign-in, use **Account provider** to choose your Matrix homeserver. The upstream default is `matrix.org`.

## HTTPS, sessions & privacy

For normal use, serve Sable through an **HTTPS reverse proxy with a browser-trusted certificate**. Point the proxy at the host's configured HTTP port, or container port `8080` if it shares the container's Docker network. Preserve the upstream response headers and browse the HTTPS address. A plain LAN HTTP address is not a secure browser context and is insufficient for full encrypted-client functionality. Do not expose the HTTP port directly to the internet.

Client sessions and cryptographic state live in the browser profile; account data is handled by your Matrix homeserver. Set up Matrix key backup/recovery before clearing site data or switching browsers. Container appdata is not a backup of browser encryption keys.

The bundled configuration retains upstream external push, URL-embed, and GIF services. Self-hosting the frontend does not make those services local or disable outbound requests. Review the upstream configuration and your homeserver's privacy policies before use.

**Verification scope:** a clean, mount-free instance of the upstream image passed an HTTP/configuration smoke test. Login and end-to-end encrypted messaging have not been acceptance-tested for this template.

## Optional custom configuration

Most users can leave the bundled configuration in place and choose their homeserver at sign-in. For custom endpoints or deployment policy:

1. Obtain the `config.json` matching your image release from the upstream source or image.
2. Edit it and create a real JSON file on the host before adding a mount.
3. Add an Advanced Unraid **Path** mapping from that existing file to `/app/config.json`, in **read-only** mode.
4. Maintain your custom file across upgrades and review upstream schema changes.

Do not mount an empty directory over `/app`. Do not map a nonexistent host file—Docker may create a directory instead, breaking startup. No custom mapping is required or included by default.

## Weekly release check

The [GitHub Actions checker](https://github.com/imzenreally/unraid-community-apps/actions/workflows/check-sable-updates.yml) runs Mondays at **17:23 UTC**, on relevant pushes, and through manual **Run workflow** dispatch. GitHub may delay scheduled runs. It needs no added repository secrets and uses read-only permissions.

It paginates the official Forgejo releases, ignores drafts/prereleases/nightlies, and compares stable versions numerically with the tag in `templates/sable.xml`. Results appear as JSON in the logs and in the job summary. It checks the repository template—not your installed container—and never commits changes or deploys upgrades.

From the repository root, using Python 3.9+:

```bash
python3 scripts/check_sable_updates.py
python3 scripts/check_sable_updates.py --fail-on-update
```

- **Exit 0:** successful check; without `--fail-on-update`, an available update is reported without failing.
- **Exit 10:** newer stable release available when `--fail-on-update` is supplied.
- **Exit 1:** check failed; no reliable update result.

The workflow uses `--fail-on-update`, deliberately marking a newer release as an unsuccessful run so GitHub Actions failure notifications can flag it, according to your notification settings. This checks release versions, **not Docker manifest publication or runtime compatibility**. Review and test the image before manually changing the template tag. Other repository apps are not monitored by this checker.

## Support & licensing

- [Template issues](https://github.com/imzenreally/unraid-community-apps/issues)
- [Upstream source](https://git.sable.moe/SableClient/sable-next)
- [Upstream releases](https://git.sable.moe/SableClient/sable-next/releases)
- [License](https://git.sable.moe/SableClient/sable-next/src/branch/main/LICENSE): AGPL-3.0-or-later, with upstream's additional Apple App Store permission
- [Trademarks and logo policy](https://git.sable.moe/SableClient/sable-next/src/branch/main/TRADEMARKS.md)

The Sable logo is CC0-1.0. [`assets/sable.png`](../assets/sable.png) is an unmodified copy of the [upstream logo](https://app.sable.moe/icons/logo-192x192.png), used under CC0-1.0. Its inclusion does not imply endorsement.
