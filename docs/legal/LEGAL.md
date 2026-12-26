# Distribution, licensing, and privacy

## Source-only boundary

Do not commit or distribute Apple IPSW contents, extracted userland, dyld caches, system apps, fonts, SDKs, device identities, signing material, APFS images, packed boot images, firmware blobs, device backups, or raw device captures through this repository. Obtain required inputs yourself subject to their applicable terms. Availability from a vendor CDN does not imply redistribution permission.

Do not commit device serials, MAC addresses, partition GUIDs, credentials, personal information, or private operational notes. Review text and patches as well as binaries: logs and source configuration can contain identifying data. Ignore rules are a convenience, not a complete privacy or licensing audit.

## Component licenses

See the [component provenance review](COMPONENTS.md) for current source evidence
and specific unresolved input-provenance gaps.

No blanket MIT license is asserted over this project or its dependencies. HakiOS/XNU, loader/boot components, Linux-derived drivers, Mesa, and other dependencies retain their own licenses and notices. Before exporting source changes, inventory each component's origin, applicable license, modifications, and distribution obligations. Do not copy a reference repository's license onto unrelated source or assume its license review covers this port.

An original-content license for this outer repository has not yet been selected. This page is not a license grant. Exported patches preserve source notices and refer to pinned upstream projects; no new blanket license is applied. A complete component inventory and owner-approved licensing choice are still required before a formal release. Imported SDM845/Mi 8 driver work requires particular review of its upstream provenance and license boundaries; successful patch replay is not a licensing audit.

## Independence

This is an independent experimental research project. It is not affiliated with or endorsed by Apple, Xiaomi, Qualcomm, or the authors of reference ports. Hardware and software names identify compatibility targets, not endorsement.
