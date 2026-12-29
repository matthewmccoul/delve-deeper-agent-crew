version 0.1 · T006 · development-asset-curator · status: draft for the Producer · inputs read: work/T006/briefs/T006-curator-register.md, work/T006/register/*.md, work/T006/plan.md, work/asset_sources.md, work/placeholders.csv, the build scripts in work/T006/assets/*/ and the licence lines in work/T006/assets/_downloads/makehuman/packs/ · evidence: STATIC (licence lines read in the pack files; use in the models read from the build scripts)

# Credits and licence list: models in the T006 set now

Pack pages: `https://files.makehumancommunity.org/asset_packs/<pack>/` (pack name in brackets). Each line quotes the licence line of the file itself. Nothing here decides a licence question; open items are in part (c).

## (a) CC BY pieces in a model now (11)

Attribution text per piece: `<title>, by <author>, <licence>, <page>`.

1. **punkduck_medieval_boots** (shoes03), by punkduck. File line: `# license CC BY 4.0`. Page: https://files.makehumancommunity.org/asset_packs/shoes03/ . Used in: bandit, healer, innkeeper, seer, shopkeeper, hobb, mysterious_figure.
2. **punkduck_medieval_dress** (dress03), by punkduck. File line: `# license CC BY 4.0`. Page: https://files.makehumancommunity.org/asset_packs/dress03/ . Used in: healer, shopkeeper.
3. **elvs_ladies_apron** (dress02), by Elvaerwyn. File line: `# license CC_by`. Page: https://files.makehumancommunity.org/asset_packs/dress02/ . Used in: innkeeper, shopkeeper.
4. **elvs_male_shirt_untucked_bd1** (shirts02), by Elvaerwyn. File line: `# license CC_by`. Page: https://files.makehumancommunity.org/asset_packs/shirts02/ . Used in: innkeeper.
5. **elvs_braid_bun** (hair02), by Elvaerwyn. File line: `# license: CC-BY`. Page: https://files.makehumancommunity.org/asset_packs/hair02/ . Used in: healer, shopkeeper.
6. **elvs_charity_veil1** (hats03), by Elvaerwyn. File line: `# license: CC-BY`. Page: https://files.makehumancommunity.org/asset_packs/hats03/ . Used in: seer, shopkeeper.
7. **elvs_scruffy_beard1** (people4_extra), by Elvaerwyn. File line: `# license: CC-BY` (the .mhmat carries `license CC-BY`, author Elvaerwyn). Page: https://files.makehumancommunity.org/asset_packs/people4_extra/ . Used in: innkeeper.
8. **elvs_lady_hippy_hair** (people4_extra, hair), by Elvaerwyn. File line: `# license CC_by`. Page: https://files.makehumancommunity.org/asset_packs/people4_extra/ . Used in: seer.
9. **mindfront_knitted_hat_01** (hats03), by Mindfront (Sweden). File line: `# license CC BY 4.0`. Page: https://files.makehumancommunity.org/asset_packs/hats03/ . Used in: hobb.
10. **mindfront_cardigan_long_open_front** (shirts02), by Mindfront (Sweden). File line: `# license CC BY 4.0`. Page: https://files.makehumancommunity.org/asset_packs/shirts02/ . Used in: healer, seer, hobb.
11. **mindfront_knitted_sweater_01** (shirts02), by Mindfront (Sweden). File line: `# license CC BY 4.0`. Page: https://files.makehumancommunity.org/asset_packs/shirts02/ . Used in: hobb.

Terrain (CC BY-free, listed for the attribution page):

- **USGS 3DEP heights**: "Terrain Tiles; 3DEP data courtesy of the U.S. Geological Survey" (https://www.usgs.gov/3dep). Public domain per the source; the line is given as requested. Used in: town_terrain.
- **Grass004, Ground054, Rock030, Snow002** (ambientCG), licence CC0. Pages: https://ambientcg.com/view?id=Grass004 (and Ground054, Rock030, Snow002). Used in: town_terrain.
- **cobblestone_color** (Poly Haven), by Rob Tuytel, CC0 per the page (https://polyhaven.com/a/cobblestone_color). The exact licence sentence was not captured; see (c). Used in: town_terrain.

CC0 base and pieces (no attribution required; recorded for the list): MakeHuman base mesh and rig (LICENSE.ASSETS.md, CC0 1.0); toigo_wool_pants (`# license CC0`); donitz_monk_robe (`# license: CC0`); donitz_monk_robe_hood (`# license: CC0`) (bandit, mysterious_figure); rehmanpolanski pieces whose .mhclo says `# license CC0` (see (b): their .obj files say AGPL3, so they are excluded).

## (b) Pieces with a stricter licence line, in a model now (excluded list)

These are on the user's excluded list (work/T006 temp note t006-licences). They are in the models below and must come out before release. Quoted lines:

(Pack folder names for these five and the skin were not checked; the file names are as in the build scripts.)

- **rehmanpolanski_viking_tunic**. .mhclo: `# license CC0`. .obj (tunicviking.obj): `# license AGPL3 (see also http://www.makehuman.org/doc/node/external_tools_license.html)`. **In: bandit, bandit_boss.**
- **rehmanpolanski_viking_pants**. .mhclo `# license CC0`; pantsviking.obj `# license AGPL3 (see also http://www.makehuman.org/doc/node/external_tools_license.html)`. **In: bandit_boss.**
- **rehmanpolanski_viking_boots**. .mhclo `# license CC0`; bootsviking.obj `# license AGPL3 (see also http://www.makehuman.org/doc/node/external_tools_license.html)`. **In: bandit_boss.**
- **rehmanpolanski_beard_viking**. .mhclo `# license CC0`; beardviking.obj `# license AGPL3 (see also http://www.makehuman.org/doc/node/external_tools_license.html)`. **In: bandit_boss.**
- **rehmanpolanski_moustache_viking**. .mhclo `# license CC0`; moustacheviking.obj `# license AGPL3 (see also http://www.makehuman.org/doc/node/external_tools_license.html)`. **In: bandit_boss.**
- **rehmanpolanski_skin_viking_tattoos**. .mhmat line 11: `# This file is licensed AGPLv3`. **In: bandit_boss (skin).**

Rule applied: the stricter line in the file decides, as the temp note says. The page lists CC0, the file says AGPL. Report, not decided here.

## (c) Open licence questions (no licence line, or not recorded)

No licence line in the file (the pack page lists a licence; the file was not checked to say so):

- **mindfront_aksel_skin** (skin). In: bandit.
- **toigo_light_skin_male_freckles** (skin). In: mysterious_figure.
- **onlytheghosts_old_eurasian_male** (skin). In: hobb.
- **onlytheghosts_old_eurasian_female** (skin). In: seer, shopkeeper.
- **onlytheghosts_middle_aged_eurasian_female** (skin). In: healer.
- **toigo_light_skin_male_ginger** (skin). In: innkeeper.

Not checked in the file:

- **mindfront_eyebrows_01** (eyebrows01). Page says CC0; the file line was not checked. In: hobb.

Texture file with no recorded licence:

- **bunstex12.png** (hair texture for elvs_braid_bun). Licence not recorded. In: shopkeeper.

Terrain:

- **Poly Haven cobblestone_color**: the exact licence sentence on the page is not captured; the summary says CC0. In: town_terrain.
- **rock_from_terrain_4.jpg** (rock picture cut from Rock030): the licence is as recorded in its own task and was not re-checked in this run. In: mon_2, mine_entrance.

Current terrain file is work/T006/assets/town_terrain/town_terrain.glb (after fix_rock_scale.py); town_terrain_r3.glb, town_terrain_r4.glb and town_terrain_r5.glb are earlier and not used. The credits above apply to it.

Rock texture for the town (unapproved-free, added this run): **rock_town.png** (work/T006/assets/textures/rock_town.png), from ambientCG Rock030 (CC0, https://ambientcg.com/view?id=Rock030), same source as the terrain rock above. Use not decided.

Rock picture used by the mine entrance and by mon_2: **rock_from_terrain_4.jpg**, cut from the Rock030 colour map (CC0). Its recorded licence comes from its own task and was not re-checked here. Open: see the item below.

## Licences found on 2026-12-23 (from `work/T006/register/T006-curator-licences.md`, which has the page for each)

- CC0, by the pack page of the MakeHuman community: the skins mindfront_aksel_skin (Mindfront), toigo_light_skin_male_freckles and toigo_light_skin_male_ginger (MargaretToigo), onlytheghosts_old_eurasian_male, _old_eurasian_female and _middle_aged_eurasian_female (OnlyTheGhosts); rehmanpolanski_viking_tunic, _pants, _boots, _beard_viking and _moustache_viking (Rehman Polanski).
- CC0, by the site's licence page: cobblestone_color (Poly Haven).
- CC0, by its own file: mindfront_eyebrows_01 (Mindfront).
- CC-BY, version not stated, credit needed: elvs_braid_bun with its picture bunstex12.png, by Elvaerwyn.
- Open: rehmanpolanski_skin_viking_tattoos. The pack page says CC0, the file itself says AGPLv3.
