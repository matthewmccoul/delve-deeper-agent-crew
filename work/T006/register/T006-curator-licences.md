version: 1 | task: T006 | run: T006-curator-licences | author: development-asset-curator | status: done (licence lookups; no downloads, no models, no editor; no edits to work/asset_sources.md or work/placeholders.csv) | inputs read: work/T006/briefs/T006-curator-licences.md, work/T006/plan.md, work/T006/register/T006-curator-register-4.md, licence and author lines in the .mhclo and .mhmat files under work/T006/assets/_downloads/makehuman/packs/ | evidence: STATIC (pages read through WebFetch and WebSearch; file lines read with grep; nothing run)

# Licence lookups

Method: the community pack pages `https://static.makehumancommunity.org/assets/assetpacks/<pack>.html` and the MakeHuman asset-pack index `https://static.makehumancommunity.org/assets/assetpacks.html` were read. The per-asset pages on `files.makehumancommunity.org` returned HTTP 403, so they were not read. Quotes are as the page reader returned them, not checked against raw HTML. The pack pages give a licence per pack or per table row, not per file. Where a file on disk states a licence, that line was read with grep.

| piece | licence | author | page that says so | words (page) | notes |
|---|---|---|---|---|---|
| mindfront_aksel_skin | CC0 | Mindfront | https://static.makehumancommunity.org/assets/assetpacks/skins02.html | "Natural male skins, shared under CC0" | Table row: CC0. The .mhmat on disk has no licence line. Pack-level line only. |
| toigo_light_skin_male_freckles | CC0 | MargaretToigo | https://static.makehumancommunity.org/assets/assetpacks/skins02.html | "Natural male skins, shared under CC0" | Table row: CC0. .mhmat has no licence line. |
| toigo_light_skin_male_ginger | CC0 | MargaretToigo | https://static.makehumancommunity.org/assets/assetpacks/skins02.html | "Natural male skins, shared under CC0" | Table row: CC0. .mhmat has no licence line. |
| onlytheghosts_old_eurasian_male | CC0 | OnlyTheGhosts | https://static.makehumancommunity.org/assets/assetpacks/skins02.html | "Natural male skins, shared under CC0" | Table row: CC0. .mhmat has no licence line. |
| onlytheghosts_old_eurasian_female | CC0 | OnlyTheGhosts | https://static.makehumancommunity.org/assets/assetpacks/skins01.html | "Natural female skins, shared under CC0" | Table row: CC0. .mhmat has no licence line. |
| onlytheghosts_middle_aged_eurasian_female | CC0 | OnlyTheGhosts | https://static.makehumancommunity.org/assets/assetpacks/skins01.html | "Natural female skins, shared under CC0" | Table row: CC0. .mhmat has no licence line. |
| bunstex12.png (texture of elvs_braid_bun) | CC-BY, version not stated | Elvaerwyn | https://static.makehumancommunity.org/assets/assetpacks.html (hair02 listed under this line); on disk: elvs_braid_bun.mhclo, lines 3-4 | "Mesh assets shared under CC-BY" | Covered by the .mhclo's `# license: CC-BY`. No version anywhere (page, .mhclo or .mhmat). The .png and its .mhmat carry no licence line of their own. Pack line says "Mesh assets", so whether it covers a texture is not stated. Attribution to Elvaerwyn needed if used. |
| Poly Haven cobblestone_color | CC0 (site licence page) | Poly Haven (asset page not read) | https://polyhaven.com/license | "Our assets are all licensed as CC0" | Attribution: "You do not need to give credit or attribution when using them (although it is appreciated)." Commercial: "You can use our assets for any purpose, including commercial work." Modification: not named on the page; the page quotes the CC0 FAQ: "Anyone can then use the work in any way and for any purpose". |
| rehmanpolanski_viking_tunic | CC0 | Rehman Polanski | https://static.makehumancommunity.org/assets/assetpacks/suits02.html | "shared under CC0" | Same CC0 in its .mhclo (`# license CC0`). |
| rehmanpolanski_viking_pants | CC0 | Rehman Polanski | https://static.makehumancommunity.org/assets/assetpacks/suits02.html | "shared under CC0" | Same CC0 in its .mhclo. |
| rehmanpolanski_viking_boots | CC0 | Rehman Polanski | https://static.makehumancommunity.org/assets/assetpacks/suits02.html | "shared under CC0" | Same CC0 in its .mhclo. |
| rehmanpolanski_beard_viking | CC0 | Rehman Polanski | https://static.makehumancommunity.org/assets/assetpacks/bodyparts05.html | "A set of beards and moustaches shared under CC0." | Same CC0 in its .mhclo. |
| rehmanpolanski_moustache_viking | CC0 | Rehman Polanski | https://static.makehumancommunity.org/assets/assetpacks/bodyparts05.html | "A set of beards and moustaches shared under CC0." | Same CC0 in its .mhclo. |
| rehmanpolanski_skin_viking_tattoos | CC0 on the pack page; **AGPLv3 in the file** | Rehman Polanski (pack page); the file's header also credits Data Collection AB, Joel Palmius and Jonas Hauquier | https://static.makehumancommunity.org/assets/assetpacks/skins02.html (CC0); file: rehmanpolanski_skin_viking_tattoos.mhmat, line 11 | page: "Natural male skins, shared under CC0". File: "This file is licensed AGPLv3" | **Conflict.** The file says AGPLv3 and the pack page says CC0. Per the t006-licences note, leave it out. |

## Not found

Nothing in the list was left without a licence found, except where noted: none of the rows above is "not found". The per-asset pages were not reachable (HTTP 403 on files.makehumancommunity.org), so each row rests on the pack-level line plus the file's own line where one exists.

Searches that did not find a page of their own: toigo freckles (an OpenGameArt mirror in a search snippet says CC0; that mirror page returned 403 and is not used here); Poly Haven asset page for cobblestone_color (not read); Elvaerwyn braid bun by name (no MakeHuman page found).

## Line for the user (must not stay in a game that is sold)

- `rehmanpolanski_skin_viking_tattoos`: its file says AGPLv3, so it must not be in a game that is sold, even though its pack page says CC0.

Also for the Producer (not part of the eight): `wdg_scruffy_beard` says AGPL3 in its .mhclo though the bodyparts05 page lists it as CC0; it is already on the leave-out list in the t006-licences note.

STATUS: done
OUTPUTS: work/T006/register/T006-curator-licences.md
ISSUES: (1) Producer: the per-asset MakeHuman pages were not reachable, so the rows use pack-level licence lines; treat as CC0/CC-BY at pack level. (2) Producer and user: rehmanpolanski_skin_viking_tattoos conflicts (page CC0, file AGPLv3); it stays out. (3) Elvaerwyn bunstex12.png: CC-BY version not stated, and the pack line says "Mesh assets"; a texture may need the owner's confirmation. (4) Poly Haven cobblestone_color: asset page not read; site licence page applies. (5) Chat session: join this table into the register if wanted; I did not edit asset_sources.md or placeholders.csv (temp note t006-register).
