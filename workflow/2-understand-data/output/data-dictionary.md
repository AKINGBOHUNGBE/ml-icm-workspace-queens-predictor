# Data dictionary

Source columns only. Meanings come from the PLUTO 24v2 data dictionary (PDF in the PLUTO zip). "Gaps" are counted on the 7,843 labelled rows.
A column listed here is **available**, not chosen. Features are chosen in stage 3d.

## PLUTO: finding the lot

| Column | Meaning | Gaps |
|---|---|---|
| `borocode`, `block`, `lot` | Borough (4 = Queens), tax block and tax lot. Together they identify one lot. | none |
| `bbl` | The three above joined into one number. | none |
| `address` | One address for the lot. A lot can have others that aren't listed. | 11 without a house number |
| `zipcode` | A ZIP valid for one of the lot's addresses. | none |

## PLUTO: size

| Column | Meaning | Gaps |
|---|---|---|
| `lotarea` | Land area, sq ft. | none |
| `bldgarea` | Total floor area of all buildings, sq ft. A rough estimate. `0` = unavailable or no building. | 33 are `0` |
| `resarea` | Floor area for living space, sq ft. | 55 missing, 2 are `0` |
| `numfloors` | Floors in the tallest building. Halves mean a partial floor. | 40 missing |
| `unitsres` | Number of homes on the lot. | 34 are `0` |
| `unitstotal` | Homes plus other units, such as shops. | 33 are `0` |
| `lotfront`, `lotdepth` | Lot width on the street and depth, ft. | 5 and 6 are `0` |
| `bldgfront`, `bldgdepth` | Building width on the street and depth, ft. | 42 are `0` in each |
| `builtfar` | Floor area divided by lot area. | 33 are `0` |

## PLUTO: type and age

| Column | Meaning | Gaps |
|---|---|---|
| `bldgclass` | Building type code. A = one-family, B = two-family, C0 = three-family, S = home with a shop, V = vacant. | none |
| `landuse` | Broad use, 1 to 11. 1 = one- and two-family. | none |
| `yearbuilt` | Year built. Reliable for the decade, not the exact year. `0` = unknown. | 35 are `0` |
| `yearalter1`, `yearalter2` | Years of major alterations. `0` = none recorded. | 7,351 and 7,771 are `0` |
| `proxcode` | 1 = detached, 2 = semi-attached, 3 = attached, 0 = not available. | 106 are `0` |
| `bsmtcode` | Basement type. 0 = none, 1–4 = full or partial and above or below grade, 5 = unknown. | 356 are `5` |
| `ext` | E = extension, G = garage, EG = both, N = none. | 133 missing |
| `lottype` | Position on the block. 3 = corner, 5 = inside, 0 = unknown. | 49 are `0` |
| `irrlotcode` | Y = irregular shape, N = regular. | none |

## PLUTO: value, zoning and location

| Column | Meaning | Gaps |
|---|---|---|
| `assessland`, `assesstot` | The city's assessed value of the land, and of land plus building. A set percentage of estimated market value. | 6 are `0` in each |
| `zonedist1` | Main zoning district. | none (46 levels) |
| `residfar` | Most residential floor area allowed, relative to lot area. | 43 are `0` |
| `schooldist` | School district. | none (7 levels) |
| `latitude`, `longitude` | Approximate position of the lot. | none |

## Sales files

| Column | Meaning | Use |
|---|---|---|
| `BOROUGH`, `BLOCK`, `LOT` | Lot keys | Join to PLUTO |
| `BUILDING CLASS CATEGORY` | Broad type at the time of sale | Eligibility filter |
| `SALE PRICE`, `SALE DATE` | Recorded price and date | Label, and medians of earlier sales. `SALE DATE` stands in for the date in the request. |
| All others | See "Columns that would leak the answer" in `data-notes.md` | Not used |
