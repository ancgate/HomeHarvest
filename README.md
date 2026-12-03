<img src="https://github.com/ZacharyHampton/HomeHarvest/assets/78247585/d1a2bf8b-09f5-4c57-b33a-0ada8a34f12d" width="400">

**HomeHarvest** is a real estate data library that extracts and formats US property data in the style of MLS listings.

- 🤖 [HomeHarvest MCP](https://homeharvestdata.com/mcp) - Property data inside your AI agent.
- 🏡 [Modern Realty](https://www.modernrealty.io/?utm_source=github&utm_medium=readme&utm_campaign=homeharvest) - Real estate agent? Modern Realty writes your lead texts.

## HomeHarvest Features

- **Listing Types**: Homes for sale, sold, pending, for rent, or several at once
- **Open Houses**: Upcoming open houses, or open houses in a date window
- **Agent Contacts**: Listing agent and office (and the buyer's agent on sold homes), with phone and email
- **Data Format**: Structures data to resemble MLS listings
- **Export Options**: Save as CSV, Excel, or return as Pandas/Pydantic/Raw
- **Flexible Filtering**: Filter by beds, baths, price, sqft, lot size, year built
- **Time-Based Queries**: Search by hours, days, or specific date ranges
- **Sorting**: Sort results by price, date, size, or last update
- **Feature & Keyword Search**: Find listings on a cul-de-sac, corner lot, with a pool, ... or any free-text keyword
- **Land Categories**: Farms & ranches, hunting, timberland, lakefront, riverfront, oceanfront, waterfront, ...
- **Real Distances (OpenStreetMap)**: Filter or annotate by distance to cul-de-sacs, water, paved roads, schools, power lines, ...
- **No 10,000-Result Ceiling**: `limit=None` splits big searches automatically by listing type, price and sold date
- **Steady Request Rate**: Optional shared `requests_per_second` limit on top of the core's retries and 429 handling
- **Tracking Over Time**: Re-run a saved search (e.g. weekly) and get new listings, price cuts, under contract, sold and removed; interrupted runs resume
- **Maps**: Export to OpenStreetMap (HTML), Google Maps, KML (Google Earth / My Maps), CSV and GeoJSON, with clustering and highlighted matches
- **Location Lists**: States, counties, cities and ZIP codes, city/town/village types, plus location roll-ups of your results
- **Opt-in Extra Data**: Property history, environmental risk (flood, fire, heat, wind, air), insurance estimates, rent estimates and neighborhood medians
- **Runs on Cloudflare Workers**: The same `scrape_property()` call works in a Cloudflare Python Worker (Pyodide), no server needed

![homeharvest](https://github.com/ZacharyHampton/HomeHarvest/assets/78247585/b3d5d727-e67b-4a9f-85d8-1e65fd18620a)

## Installation

```bash
pip install -U homeharvest
```
  _Python version >= [3.11](https://www.python.org/downloads/) required. Upgrading from 0.9? See the [2.0.0 release notes](https://github.com/ZacharyHampton/HomeHarvest/releases/tag/v2.0.0)._

## Usage

### Python

```py
from homeharvest import scrape_property

properties = scrape_property(
    location="San Diego, CA",
    listing_type="sold",  # for_sale, for_rent, pending
    past_days=30
)

properties.to_csv("results.csv", index=False)
print(f"Found {len(properties)} properties")
```

### Flexible Location Formats
```py
# Accepts: zip code, city, "city, state", full address, neighborhood, county, state
properties = scrape_property(
    location="San Diego, CA",  # or "92104", "San Diego", "1234 Main St, San Diego, CA 92104"
    radius=5.0  # Optional: search within radius (miles) of an address
)
```

### Advanced Filtering Examples

#### Time-Based Filtering
```py
from datetime import datetime, timedelta

# Filter by hours or use datetime/timedelta objects
properties = scrape_property(
    location="Austin, TX",
    listing_type="for_sale",
    past_hours=24,  # or timedelta(hours=24) for Pythonic approach
    # date_from=datetime.now() - timedelta(days=7),  # Alternative: datetime objects
    # date_to=datetime.now(),  # Automatic hour precision detection
)

# Date filters also work across several listing types (each on its own date)
properties = scrape_property(location="Warren, MI", past_days=1)  # listed, sold, or pending yesterday
```

#### Property Filters
```py
# Combine any filters: beds, baths, sqft, price, lot_sqft, year_built
properties = scrape_property(
    location="San Francisco, CA",
    listing_type="for_sale",
    beds_min=3, beds_max=5,
    baths_min=2.0,
    sqft_min=1500, sqft_max=3000,
    price_min=300000, price_max=800000,
    year_built_min=2000,
    lot_sqft_min=5000
)
```

#### Open Houses
```py
# Listings with an open house this weekend (or open_house=True for any upcoming one)
properties = scrape_property(
    location="Austin, TX",
    listing_type="for_sale",
    open_house_from="2026-11-28",
    open_house_to="2026-11-29"
)
print(properties[["formatted_address", "next_open_house_start", "agent_name", "agent_phones"]])
```

#### Sorting & Listing Types
```py
# Sort options: list_price, list_date, sqft, beds, baths, last_update_date
# Listing types: "for_sale", "for_rent", "sold", "pending", "off_market", list, or None (common types)
properties = scrape_property(
    location="Miami, FL",
    listing_type=["for_sale", "pending"],  # Single string, list, or None
    sort_by="list_price",  # Sort field
    sort_direction="asc",  # "asc" or "desc"
    limit=100
)
```

#### Extra Property Data
```py
# Price history, tax history, schools, buyer's agent, median rent, insurance (one extra request per 20 homes)
properties = scrape_property(
    location="Dallas, TX",
    listing_type="sold",
    past_days=30,
    extra_property_data=True
)
```

#### Pagination Control
```py
# Sequential mode with early termination (more efficient for narrow filters)
properties = scrape_property(
    location="Los Angeles, CA",
    listing_type="for_sale",
    updated_in_past_hours=2,  # Narrow time window
    parallel=False  # Fetch pages sequentially, stop when filters no longer match
)

# Offset for chunks: rows 200-399
properties = scrape_property(location="Los Angeles, CA", listing_type="for_sale", offset=200, limit=200)
```

#### Date Filters With Several Listing Types
```py
# past_days / past_hours / date_from-date_to work with listing_type=None or a list of types.
# Each type is filtered on its own date (for_sale/for_rent: list_date, sold: sold_date, pending: pending_date).
properties = scrape_property(location="Warren, MI", past_days=1)  # for_sale, for_rent, sold and pending
properties = scrape_property(location="Warren, MI", listing_type=["for_sale", "sold"], past_days=7)
```

#### More Than 10,000 Results
Realtor.com returns at most 10,000 results per search. With `limit=None` (or any limit above 10,000) HomeHarvest
splits the search automatically and merges the pieces (duplicates removed):

1. one search per listing type, when several are requested;
2. **for sale / for rent / pending**: price bands ($0-50k, 50-100k, 100-250k, 250-500k, 500k-1M, 1-2.5M, 2.5-5M,
   5M+, within your `price_min`/`price_max`), each halved until it fits;
3. **sold**: sold-date ranges (from `past_days` / `date_from`-`date_to`, else since 1990), halved until they fit.

```py
everything = scrape_property(location="Florida", listing_type="for_sale", property_type=["land"], limit=None)
```

Off-market searches can't be split and stop at 10,000 with a warning, as does a single price (or day) shared by
more than 10,000 listings. Listings without a list price (some apartment rentals) are missed by price bands.
A whole-state search can take many requests; with `requests_per_second=2` that's minutes, not seconds.

#### Steady Request Rate
The core already retries, keeps at most 4 requests in flight and pauses everyone on a 429. For long jobs (whole
states, `limit=None`, tracking) you can also cap the steady rate. The limit is shared by every thread and search in
the process that talks to the same host.

```py
properties = scrape_property(
    location="Austin, TX",
    requests_per_second=1.0,  # default None (no extra limit); +/-20% jitter
)
```

A 403 raises `AuthenticationError`, a lasting 429 `RateLimitError`, and connection problems `NetworkError` (see
[Exceptions](#exceptions-and-warnings)). If an opt-in `include_*` lookup fails, the search results are still returned.

### Feature & Keyword Search (cul-de-sac, corner lot, pool, ...)

Realtor.com has no "cul-de-sac" filter, but listings mention it in their tags, feature details or description.
`features` matches named features, `keywords` matches any free text. Matching is tolerant of spelling
("cul de sac", "Cul-De-Sac" and "culdesac" all match), ignores negations ("no pool") and tells you *why*
each listing matched.

```py
from homeharvest import scrape_property, list_features

properties = scrape_property(
    location="Lehigh Acres, FL",
    listing_type="for_sale",
    property_type=["land"],
    features=["cul_de_sac"],           # named features (see list_features())
    keywords=["city water", "paved"],  # any free text
    match_mode="any",                  # "any" (default) or "all" terms of each group
)
print(properties[["formatted_address", "list_price", "matched_features", "matched_keywords", "feature_evidence"]])
#   feature_evidence -> 'cul_de_sac: description: "…Build your dream home on this quiet Cul-De-Sac lot…"'

print(list_features())  # [{'key': 'cul_de_sac', 'label': 'Cul-de-sac', 'group': 'feature', ...}, ...]
```

Some useful features: `cul_de_sac`, `likely_cul_de_sac` (also streets ending in Ct / Court / Cir / Cove,
broader but less precise), `dead_end`, `corner_lot`, `quiet_street`, `oversized_lot`, `paved_road`, `cleared_lot`,
`city_water_sewer`, `well_septic`, `utilities_available`, `pool`, `golf_course`, `gated_community`, `view`,
`canal_front`, `garage`, `rv_boat_parking`, `fenced_yard`, `no_hoa`, `single_story`, `basement`, `fireplace`,
`solar`, `new_construction`.

> Matching runs on the listings the search returns (up to `limit`), so combine it with `location`,
> `listing_type`, `property_type` and price/size filters to search a wide enough set.
> Already have a DataFrame? `filter_properties(df, features=[...], keywords=[...])` filters it without a new search.

### Land & "Nearby" Categories

`nearby` filters by what the land is or what it is next to:

| Category | Matches |
|---|---|
| `farms_and_ranches` | farm/ranch/agricultural land, pasture, livestock, groves, FARM listings |
| `hunting` | hunting land, deer/turkey/waterfowl, food plots, deer stands |
| `timberland` | timber, wooded acreage, forest, tree farms |
| `undeveloped` | vacant / raw / unimproved land (land listings with no structure) |
| `recreational` | camping, RV/ATV, fishing, hiking, cabins, getaways |
| `commercial` | zoned commercial, mixed use, industrial, warehouse, COMMERCIAL listings |
| `horse` | horse/equestrian property, paddocks, riding arenas, stables |
| `homesite` | buildable lots, building sites, "ready to build" |
| `house` | the property includes a home |
| `lakefront` / `riverfront` / `oceanfront` | on or with access to a lake / river or creek / ocean, gulf, bay or beach |
| `waterfront` | any of lakefront, riverfront, oceanfront or canal front, plus docks and seawalls |

```py
properties = scrape_property(
    location="Polk County, FL",
    property_type=["land", "farm"],
    nearby=["lakefront", "riverfront"],  # lakefront OR riverfront
    features=["paved_road"],             # AND on a paved road
)
```

`features`, `nearby` and `keywords` are separate groups combined with **AND**; `match_mode` applies inside each group.
Look-alikes are ignored: a "ranch style home with barn doors" is not a ranch, "Hunters Creek" is not hunting land.

### Real Distances to Nearby Features (OpenStreetMap)

`features=` and `nearby=` read what the **listing says**. `near=` and `far_from=` measure **real distances** to
features mapped in OpenStreetMap, so a lot 109 ft from a cul-de-sac matches even if its listing never says so.

```py
from homeharvest import scrape_property, add_nearby, list_aspects

land = scrape_property(
    location="Lehigh Acres, FL",
    property_type=["land"],
    near={"cul_de_sac": "300 ft", "paved_road": 100},  # within 300 ft of a cul-de-sac AND 100 ft of a paved road
    far_from={"power_line": "500 ft"},                  # and nothing within 500 ft of a power line
)
print(land[["formatted_address", "list_price", "cul_de_sac_ft", "cul_de_sac_name", "power_line_ft"]])

# Annotate without filtering (never drops rows); works on any DataFrame with latitude/longitude
df = add_nearby(df, ["water", "school", "grocery", "hospital"])          # water_ft, water_name, school_ft, ...
df = add_nearby(df, {"marina": "10 mi", "leisure=dog_park": "1 mi"})     # max distance per aspect, raw OSM tags
print(list_aspects())                                                   # every aspect and its default radius
```

| Aspects | |
|---|---|
| Streets | `cul_de_sac` (turning circles), `dead_end`, `road`, `paved_road`, `dirt_road`, `major_road`, `freeway` |
| Water | `water`, `lake`, `river`, `canal`, `coastline`, `beach`, `wetland`, `boat_ramp`, `marina` |
| Land | `park`, `protected_area` (state/national forests, wildlife areas), `forest`, `golf_course` |
| Services | `school`, `hospital`, `fire_station`, `grocery`, `gas_station`, `town`, `airport` |
| Nuisances | `railroad`, `power_line`, `substation`, `cell_tower`, `landfill`, `industrial`, `cemetery` |
| Anything else | a raw OSM tag: `"leisure=marina"`, `"sport~tennis\|pickleball"`, `"amenity=*"` |

- Distances are in feet: numbers are feet, strings may use `ft`, `mi`, `m`, `km`, `yd`. A list (`near=["water"]`)
  uses each aspect's default radius. Inside an area (a park, a lake) counts as 0 ft.
- Columns: `<aspect>_ft` (None = nothing within the radius) and `<aspect>_name`; `prop.nearby` with pydantic,
  `"nearby"` with raw. Distances also show in map popups.
- Proximity runs after the other filters (and after `limit`), so filter by location/type/price first.
- It uses the public Overpass API (at most 1 query/second, 80 listings per query, answers cached for 7 days in
  `~/.cache/homeharvest`). Set `overpass_url=` or `HOMEHARVEST_OVERPASS_URL` for another server, and
  `HOMEHARVEST_CACHE=off` to disable the cache.
- Results are only as complete as OpenStreetMap: a cul-de-sac without a mapped turning circle isn't found.

### Opt-in Extra Data (`True` / `False`)

Extra data is off by default. Each flag adds batched requests (20 homes each) for the returned properties only, so
pair it with filters or a `limit`. The `include_environmental_risk` / `include_insurance` / `include_market_stats`
flags share one request per batch; they also fill the core's `monthly_home_insurance`, `insurance_rate`,
`property_tax_rate` and `*_median_rent` columns when `extra_property_data` is off.

| Flag | Adds |
|---|---|
| `include_property_history=True` | Shortcut for the core's `extra_property_data=True`: `property_history`, `original_list_price`, tax history, schools, buyer's agent on sold homes, `neighborhood_median_rent` / `zip_median_rent`, `insurance_rate`, `property_tax_rate`, `monthly_home_insurance` |
| `include_environmental_risk=True` | First Street `flood/fire/heat/wind/air_factor_score` (1-10) + `_severity`, `flood_fema_zone`, `flood_insurance_requirement`, `noise_score`, `environmental_risk_url` |
| `include_insurance=True` | Realtor.com's monthly payment card: `estimated_monthly_payment`, `principal_and_interest_monthly`, `property_tax_monthly`, `monthly_home_insurance`, `hoa_monthly`, `mortgage_insurance_monthly`, `mortgage_rate`, `loan_type`, `loan_amount`, `down_payment`, `closing_cost`, `due_at_close`, plus `insurance_rate`, `property_tax_rate` and flood/fire insurance quotes |
| `include_market_stats=True` | `estimated_rent` (+ low/high), neighborhood and ZIP medians: rent, listing price, sold price, price/sqft, days on market |

```py
properties = scrape_property(
    location="Cape Coral, FL",
    listing_type="for_sale",
    limit=200,
    include_property_history=True,
    include_environmental_risk=True,
)
print(properties[["formatted_address", "list_price", "original_list_price", "flood_factor_severity", "wind_factor_score"]])
```

With `return_type="pydantic"` the same data is on `prop.property_history`, `prop.environmental_risk`,
`prop.insurance` and `prop.market_stats`; with `return_type="raw"` it is merged into the raw JSON.

### Monthly Payment Simulation

`homeharvest.mortgage` uses the same arithmetic as Realtor.com's "RealCost" monthly payment card, so you can try
other rates, down payments or terms. Realtor.com doesn't publish its formula; this one was reverse-engineered from a
card and reproduces it to the dollar ($495,000, 20% down, 30-year at 6.160% -> $2,415 + $639 + $582 = $3,636/month,
$118,800 due at close).

| Part | Formula |
|---|---|
| Principal & interest | `loan * r / (1 - (1 + r) ** -n)`, `r` = annual rate / 12, `n` = months, loan = price - down payment |
| Property tax | price x annual tax rate / 12 |
| Home insurance | price x annual insurance rate / 12 |
| HOA | the listing's monthly HOA fee |
| Mortgage insurance | only below 20% down: loan x annual PMI rate / 12. **The 0.5% default is an assumption** (Realtor.com's rate is unknown) |
| Monthly total | sum of the parts, each rounded to the dollar |
| Due at close | down payment + closing costs (default 4% of the price) |

```py
from homeharvest import estimate_payment, simulate, amortization_schedule, estimate_from_listing, add_payment_estimates

print(estimate_payment(495_000, interest_rate_pct=6.16, property_tax_pct=1.549, home_insurance_pct=1.411))
# $3,636/month  (home $495,000, 20% down, 30-year at 6.16%) ... Due at close $118,800

# Every combination of the values you vary
grid = simulate(495_000, interest_rate_pct=[5.5, 6.16, 7.0], down_payment_pct=[5, 10, 20],
                property_tax_pct=1.549, home_insurance_pct=1.411, mortgage_insurance_pct=0.5)

# Month by month (PMI stops at 78% of the price); try paying extra
schedule = amortization_schedule(495_000, interest_rate_pct=6.16, down_payment_pct=10, extra_principal_monthly=300)

# On scraped listings: each listing's own tax/insurance rates, HOA and mortgage rate (include_insurance=True)
df = scrape_property("Missouri City, TX", listing_type="for_sale", limit=50, include_insurance=True)
estimate_from_listing(df.iloc[0], down_payment_pct=10)
df = add_payment_estimates(df, down_payment_pct=10, interest_rate_pct=6.5)   # sim_total_monthly, sim_due_at_close, ...
```

Inputs are in percent (`interest_rate_pct=6.16`, `property_tax_pct=1.549`); annual dollar amounts work too
(`property_tax_annual=7668`). It's an estimate: lenders' rates, PMI and closing costs vary.

### Maps (OpenStreetMap, Google Maps, KML, CSV, GeoJSON)

Every point carries the listing details (price, beds, baths, sqft, lot, status, days on market, risk, photo,
description excerpt) and links to the listing on **Realtor.com**, **Google Maps** and **OpenStreetMap**.

```py
from homeharvest import scrape_property, to_osm_map, to_google_maps, to_kml, to_google_my_maps_csv, to_geojson, export_map

df = scrape_property(location="Lehigh Acres, FL", listing_type="for_sale", property_type=["land"])

to_osm_map(df, "lehigh.html")                      # Leaflet + OpenStreetMap, open in any browser, no API key
to_kml(df, "lehigh.kml")                           # Google Earth, Google My Maps, QGIS, ArcGIS
to_google_my_maps_csv(df, "lehigh.csv")            # Google My Maps import (split every 2,000 rows)
to_google_maps(df, "lehigh_gmaps.html", api_key="YOUR_GOOGLE_MAPS_JS_KEY")
to_geojson(df, "lehigh.geojson")
export_map(df, "lehigh.kml")                       # picks the format from the extension
```

**Clustering and highlighting.** Pass `features` / `nearby` / `keywords` to any exporter to highlight the listings
that match (red markers in a "★ Matches" layer, with the reason in the popup):

```py
to_osm_map(
    df, "lehigh_cul_de_sacs.html",
    features=["cul_de_sac"],     # highlight these
    cluster=True,                # cluster the other markers (default True)
    cluster_radius=60,           # cluster size in pixels
    disable_clustering_at_zoom=17,
    near_matches_miles=0.25,     # show matches + listings within 1/4 mile of one ("homes near a cul-de-sac")
    # only_matching=True,        # or show the matches only
)
to_kml(df, "lehigh.kml", features=["cul_de_sac"], cluster_by="proximity", cluster_radius_miles=0.5)
# cluster_by: "status" (default), "match", "zip_code", "city", "county", "proximity" or None
```

**One call: scrape + map.** `generate_map()` passes scrape options to `scrape_property()` and map options to the exporter,
and returns the DataFrame:

```py
from homeharvest import generate_map

df = generate_map(
    "Lehigh Acres, FL", "lehigh.html",
    listing_type="for_sale", property_type=["land"],
    features=["cul_de_sac"], near_matches_miles=0.25, cluster=True,
)
```

`cluster_properties(df, radius_miles=0.5)` adds `cluster_id`, `cluster_size` and cluster center columns for your own analysis.

### Location Lists & Aggregates

```py
from homeharvest import get_states, get_counties, get_cities, get_zip_codes, get_location_hierarchy, aggregate_locations

get_states()                                    # [{'code': 'AL', 'name': 'Alabama', 'fips': '01'}, ...] (50 + DC)
get_states(include_territories=True)            # + PR, GU, VI, AS, MP
get_counties("FL")                              # sorted list of Florida county names (live from Realtor.com)
get_counties("Florida", with_counts=True)       # DataFrame: county, listing_count
get_cities("FL", county="Lee")                  # cities/towns in Lee County, e.g. Cape Coral, Fort Myers, Lehigh Acres
get_zip_codes(state="FL", city="Lehigh Acres")  # ZIP codes with listings in Lehigh Acres
get_location_hierarchy("FL", county="Lee")      # rows: state, state_name, county, city, zip_code, listing_count
get_cities("FL", county="Lee", place_type=True)  # + place_type, municipal_type, incorporated, population

df = scrape_property(location="Lee County, FL", listing_type="for_sale")
aggregate_locations(df)                         # state > county > city > ZIP: counts per status, median prices, ...
aggregate_locations(df, by=["city"])            # any of: state, county, city, neighborhoods, zip_code
aggregate_locations(df, as_tree=True)           # {'FL': {'Lee': {'Lehigh Acres': {'33971': 120, ...}}}}
```

Counties, cities and ZIP codes come from Realtor.com and include places that have listings (pass
`listing_type=` to count only some types). Realtor.com files towns, villages and census-designated places
(such as Lehigh Acres) under **city**.

**City, town or village?** `add_place_types()` tells them apart using OpenStreetMap. It works on any DataFrame
with `city` and `state` columns (search results, `get_cities`, `aggregate_locations`, ...):

```py
from homeharvest import add_place_types

places = add_place_types(aggregate_locations(df, by=["state", "city"]))
# Illustrative output (the values come from OpenStreetMap at run time):
#  city          place_type  municipal_type  incorporated  population
#  Fort Myers    city        city            True          ...
#  Lehigh Acres  town        <NA>            False         ...   <- census-designated place (unincorporated)
```

- `place_type`: OpenStreetMap's settlement class by size (city / town / village / hamlet ...).
- `municipal_type`: the legal type of the place's municipal boundary (city / town / village / borough), if any.
- `incorporated`: `True` if it has its own municipal boundary, `False` for unincorporated places, `<NA>` if not found.

### Expired / Withdrawn Listings
```py
# mls_status keeps listings whose MLS status contains any of the values (case-insensitive)
properties = scrape_property(location="Austin, TX", listing_type="off_market", mls_status=["expired", "withdrawn"])
```

### Tracking Listings Over Time

`track()` runs a saved search (a **watch**) and remembers every listing in a SQLite file. Each later run reports
what changed since the previous one.

```py
from homeharvest import track, get_changes, get_history, export_changes, map_changes

result = track(
    "lehigh-land",                                  # name of the watch
    location="Lehigh Acres, FL",
    listing_type=["for_sale", "pending", "sold"],   # default: for_sale, for_rent, pending, sold
    property_type=["land"],                         # any scrape_property filter works
    db="homeharvest.db",
)
print(result.status)    # done | partial | blocked | network_down | interrupted
print(result.summary)   # {'new': 41, 'price_cut': 17, 'under_contract': 9, 'sold': 6, 'removed': 12, ...}
result.changes          # this run's changes, with each listing's data (address, price, URL, ...)
result.listings         # every listing currently active in the watch

get_changes("homeharvest.db", "lehigh-land", since="2026-11-01", types=["price_cut"])
get_history("homeharvest.db", property_id="1234567890")             # price/status timeline
export_changes("homeharvest.db", "lehigh-land", "changes.xlsx")     # Changes, Listings, History, Runs sheets
map_changes("homeharvest.db", "lehigh-land", "changes.html")        # price cuts / new / back on market in red
```

| Change | When |
|---|---|
| `new` | first time the watch sees the property |
| `price_cut` / `price_increase` | list price changed (with `amount` and `pct`; under $1 ignored) |
| `under_contract` / `back_on_market` | for sale/rent ↔ pending or contingent |
| `sold` | became sold (`new_value` = sold price) |
| `status_change` | any other status change |
| `relisted` | seen again after being removed, or got a new listing id |
| `removed` | no longer found (see below) |

- **Removed is strict.** A listing only counts as removed when every chunk of its area finished cleanly and
  wasn't capped or cut short. A failed or blocked request never "removes" anything. Sold listings that age out of
  the search are dropped silently.
- **Resume.** Each run is split into chunks: one per listing type, or per listing type and ZIP code with
  `split_by="zip_code"` (better for big areas). If a run is blocked, goes offline or is interrupted (Ctrl-C), the
  next `track()` call with the same name resumes it and skips finished chunks. `resume=False` starts fresh.
- **Saved settings.** A watch's search settings are saved with it. Calling it with different settings raises an
  error, since that would make listings look new or removed. Use another name, or `reset=True` to start over.
- `include_environmental_risk`, `include_insurance` and `include_market_stats` work here too, but only fetch data
  for listings that are new or changed, which keeps weekly runs cheap. `include_property_history` (the core's
  `extra_property_data`) comes with the search itself, so it covers every listing (one extra request per 20).
- `limit`, `offset` and `return_type` aren't accepted: tracking always collects every match.

**Command line and weekly schedule**

```bash
python -m homeharvest.tracking lehigh-land --location "Lehigh Acres, FL" --listing-type for_sale pending sold --property-type land --export changes.xlsx --map changes.html
```

It prints the summary and exits with 0 when the run finished, 1 when it stopped early (run the same command again
to resume) and 2 for bad arguments. `--help` lists every filter (`--price-max`, `--near cul_de_sac:300ft`,
`--risk`, `--split-by zip_code`, ...). After `pip install`, the same command is also available as `homeharvest-track`.

To run it every Sunday at 2:00 AM with cron (`crontab -e`):

```bash
0 2 * * 0 cd /path/to/folder && /path/to/python -m homeharvest.tracking lehigh-land --location "Lehigh Acres, FL" --property-type land --export changes.xlsx
```

On macOS, scheduled jobs can't read `~/Downloads`, `~/Documents` or `~/Desktop`, so keep the database somewhere
else, and run long jobs with `caffeinate -i` so the Mac doesn't sleep. Realtor.com may block cloud servers, so
schedule it on your own machine.

## Scenarios

### Scenario 1: Land in Lehigh Acres near a cul-de-sac, with environmental risk

```py
from homeharvest import scrape_property, to_osm_map, to_kml

land = scrape_property(
    location="Lehigh Acres, FL",
    listing_type="for_sale",
    property_type=["land"],
    limit=None,                          # every lot: big searches are split automatically
    near={"cul_de_sac": "300 ft"},       # real distance to a mapped cul-de-sac (OpenStreetMap)
    include_environmental_risk=True,     # flood, fire, heat, wind, air - fetched only for the matches
)

columns = [
    "formatted_address", "list_price", "lot_sqft", "cul_de_sac_ft", "cul_de_sac_name",
    "flood_factor_severity", "flood_fema_zone", "flood_insurance_requirement",
    "fire_factor_severity", "heat_factor_severity", "wind_factor_severity", "air_factor_severity",
    "property_url",
]
print(land[columns].sort_values("list_price"))

# Lowest flood risk first
low_flood = land.sort_values(["flood_factor_score", "list_price"])

# Map: cul-de-sac lots in red, risk in every popup, clustered; plus a KML for Google Earth / My Maps
to_osm_map(land, "lehigh_cul_de_sac_land.html", title="Lehigh Acres land near a cul-de-sac", cluster=True)
to_kml(land, "lehigh_cul_de_sac_land.kml", cluster_by="zip_code")
land.to_csv("lehigh_cul_de_sac_land.csv", index=False)
```

Two ways to say "near a cul-de-sac", which you can combine:

- `near={"cul_de_sac": "300 ft"}` measures the distance to turning circles mapped in OpenStreetMap. It finds lots
  whose listing never mentions a cul-de-sac, but misses cul-de-sacs that aren't mapped.
- `features=["cul_de_sac"]` keeps listings that **say** they're on a cul-de-sac; `features=["likely_cul_de_sac"]`
  also accepts streets ending in Ct / Court / Cir / Cove.

To see *every* lot and only highlight the cul-de-sac ones, scrape without the filter and pass it to the map:
`to_osm_map(all_land, "map.html", features=["cul_de_sac"], near_matches_miles=0.25)`, or add the distance column with
`add_nearby(all_land, ["cul_de_sac"])`.

### Scenario 2: Houses in Missouri City and their property details

```py
from homeharvest import scrape_property, to_osm_map

houses = scrape_property(
    location="Missouri City, TX",
    listing_type="for_sale",
    property_type=["single_family"],
    beds_min=3,
    include_property_history=True,     # listing/sale history, original price, price drops
    include_environmental_risk=True,   # flood, fire, heat, wind, air
    include_insurance=True,            # homeowner's insurance + monthly payment estimate
    include_market_stats=True,         # rent estimate + neighborhood/ZIP medians
)

print(houses[[
    "formatted_address", "list_price", "original_list_price", "last_price_change_amount",
    "beds", "full_baths", "sqft", "year_built", "hoa_fee", "estimated_value",
    "monthly_home_insurance", "estimated_monthly_payment", "estimated_rent",
    "neighborhood_median_listing_price", "flood_factor_severity", "property_url",
]])

# Every detail of one property (pydantic gives the nested history/risk objects)
house = scrape_property(location=houses.iloc[0]["formatted_address"], return_type="pydantic",
                        include_property_history=True, include_environmental_risk=True)[0]
for event in house.property_history or []:
    print(event.date, event.event_name, event.price)
print(house.environmental_risk)

to_osm_map(houses, "missouri_city_houses.html", title="Missouri City, TX houses for sale")
```

### Scenario 3: Waterfront hunting land, mapped
```py
from homeharvest import generate_map

generate_map(
    "Lake County, FL", "lake_county_hunting.html",
    listing_type="for_sale", property_type=["land", "farm"],
    nearby=["hunting", "timberland"], keywords=["creek"],
    only_matching=True, cluster=True,
)
```

### Scenario 4: Where are the listings? (counties -> cities -> ZIP codes)
```py
from homeharvest import get_counties, get_location_hierarchy

print(get_counties("MO", with_counts=True).sort_values("listing_count", ascending=False).head(10))
print(get_location_hierarchy("TX", county="Fort Bend"))  # includes Missouri City and its ZIP codes
```

### Scenario 5: Rentals with the neighborhood's median rent
```py
from homeharvest import scrape_property

rentals = scrape_property(location="Huntsville, AL", listing_type="for_rent", limit=200, include_market_stats=True)
rentals["vs_median_rent"] = rentals["list_price"] - rentals["neighborhood_median_rent"]
```

### Scenario 6: Every week, what changed for land in Lehigh Acres?
```py
from homeharvest import track, map_changes

result = track("lehigh-land", location="Lehigh Acres, FL", listing_type=["for_sale", "pending", "sold"],
               property_type=["land"], near={"cul_de_sac": "300 ft"}, include_environmental_risk=True)
cuts = result.changes[result.changes["change_type"] == "price_cut"].sort_values("pct")
print(cuts[["formatted_address", "old_value", "new_value", "pct", "flood_factor_severity", "property_url"]])
map_changes("homeharvest.db", "lehigh-land", "lehigh_this_week.html")
```

### Cloudflare Python Workers
HomeHarvest runs in a [Cloudflare Python Worker](https://developers.cloudflare.com/workers/languages/python/) (Pyodide) with no code changes. Requests go through the Workers `fetch` API, and pages are fetched one at a time (there are no threads). Use `return_type="pydantic"` or `"raw"`: pandas and httpx2 are not installed there. The free [open house list](https://homeharvestdata.com/free-tools/open-house-list) runs this way.

```py
# src/entry.py (pyproject.toml: dependencies = ["homeharvest"]; wrangler: compatibility_flags = ["python_workers"])
from workers import WorkerEntrypoint, Response
from homeharvest import scrape_property

class Default(WorkerEntrypoint):
    async def fetch(self, request):
        homes = scrape_property("Austin, TX", listing_type="for_sale", open_house=True, return_type="raw", limit=50)
        return Response.from_json(homes)
```

Call it inside the request handler (it waits on fetch with JSPI), not at import time. Proxies aren't supported there.

## Output
```plaintext
>>> properties.head()
    MLS       MLS # Status          Style  ...     COEDate LotSFApx PrcSqft Stories
0  SDCA   230018348   SOLD         CONDOS  ...  2023-10-03   290110     803       2
1  SDCA   230016614   SOLD      TOWNHOMES  ...  2023-10-03     None     838       3
2  SDCA   230016367   SOLD         CONDOS  ...  2023-10-03    30056     649       1
3  MRCA  NDP2306335   SOLD  SINGLE_FAMILY  ...  2023-10-03     7519     661       2
4  SDCA   230014532   SOLD         CONDOS  ...  2023-10-03     None     752       1
[5 rows x 22 columns]
```

### Using Pydantic Models
```py
from homeharvest import scrape_property

# Get properties as Pydantic models for type safety and data validation
properties = scrape_property(
    location="San Diego, CA",
    listing_type="for_sale",
    return_type="pydantic"  # Returns list of Property models
)

# Access model fields with full type hints and validation
for prop in properties[:5]:
    print(f"Address: {prop.address.formatted_address}")
    print(f"Price: ${prop.list_price:,}")
    if prop.description:
        print(f"Beds: {prop.description.beds}, Baths: {prop.description.baths_full}")
```

### Parameters for `scrape_property()`
```
Required
├── location (str): Flexible location search - accepts any of these formats:
│    - ZIP code: "92104"
│    - City: "San Diego" or "San Francisco"
│    - City, State (abbreviated or full): "San Diego, CA" or "San Diego, California"
│    - Full address: "1234 Main St, San Diego, CA 92104"
│    - Neighborhood: "Downtown San Diego"
│    - County: "San Diego County"
│    - State (no support for abbreviated): "California"
│
├── listing_type (str | list[str] | None): Choose the type of listing.
│    - 'for_sale'
│    - 'for_rent'
│    - 'sold'
│    - 'pending'
│    - 'off_market'
│    - 'new_community'
│    - 'other'
│    - 'ready_to_build'
│    - List of strings returns properties matching ANY status: ['for_sale', 'pending']
│    - None returns common listing types (for_sale, for_rent, sold, pending, off_market)
│
Optional
├── property_type (list): Choose the type of properties.
│    - 'single_family'
│    - 'multi_family'
│    - 'condos'
│    - 'condo_townhome_rowhome_coop'
│    - 'condo_townhome'
│    - 'townhomes'
│    - 'duplex_triplex'
│    - 'farm'
│    - 'land'
│    - 'mobile'
│
├── return_type (option): Choose the return type.
│    - 'pandas' (default)
│    - 'pydantic'
│    - 'raw' (json)
│
├── radius (decimal): Radius in miles to find comparable properties based on individual addresses.
│    Example: 5.5 (fetches properties within a 5.5-mile radius if location is set to a specific address; otherwise, ignored)
│
├── past_days (integer | timedelta): Number of past days to filter properties. Uses the sold date for 'sold',
│    the list date for 'for_sale' / 'for_rent', and the pending date for 'pending'.
│    Works with a list of listing types or None: each type is searched with its own date and results are merged.
│    Example: 30 (fetches properties listed/sold in the last 30 days)
│
├── past_hours (integer | timedelta): Number of past hours to filter properties (more precise than past_days). Uses client-side filtering.
│    Example: 24 or timedelta(hours=24) (fetches properties from the last 24 hours)
│    Note: Cannot be used together with past_days or date_from/date_to
│
├── date_from, date_to (string): Start and end dates to filter properties listed or sold, both dates are required.
│    (use this to get properties in chunks as there's a 10k result limit)
│    Accepts multiple formats with automatic precision detection:
│    - Date strings: "YYYY-MM-DD" (day precision)
│    - Datetime strings: "YYYY-MM-DDTHH:MM:SS" (hour precision, uses client-side filtering)
│    - date objects: date(2025, 1, 20) (day precision)
│    - datetime objects: datetime(2025, 1, 20, 9, 0) (hour precision)
│    Examples:
│      Day precision: "2023-05-01", "2023-05-15"
│      Hour precision: "2025-01-20T09:00:00", "2025-01-20T17:00:00"
│
├── updated_since (datetime | str): Filter properties updated since a specific date/time (based on last_update_date field)
│    Accepts datetime objects or ISO 8601 strings
│    Example: updated_since=datetime(2025, 11, 10, 9, 0) or "2025-11-10T09:00:00"
│
├── updated_in_past_hours (integer | timedelta): Filter properties updated in the past X hours (based on last_update_date field)
│    Accepts integer (hours) or timedelta object
│    Example: updated_in_past_hours=24 or timedelta(hours=24)
│
├── beds_min, beds_max (integer): Filter by number of bedrooms
│    Example: beds_min=2, beds_max=4 (2-4 bedrooms)
│
├── baths_min, baths_max (float): Filter by number of bathrooms
│    Example: baths_min=2.0, baths_max=3.5 (2-3.5 bathrooms)
│
├── sqft_min, sqft_max (integer): Filter by square footage
│    Example: sqft_min=1000, sqft_max=2500 (1,000-2,500 sq ft)
│
├── price_min, price_max (integer): Filter by listing price
│    Example: price_min=200000, price_max=500000 ($200k-$500k)
│
├── lot_sqft_min, lot_sqft_max (integer): Filter by lot size in square feet
│    Example: lot_sqft_min=5000, lot_sqft_max=10000 (5,000-10,000 sq ft lot)
│
├── year_built_min, year_built_max (integer): Filter by year built
│    Example: year_built_min=2000, year_built_max=2024 (built between 2000-2024)
│
├── sort_by (string): Sort results by field
│    Options: 'list_date', 'sold_date', 'list_price', 'sqft', 'beds', 'baths', 'last_update_date'
│    Example: sort_by='list_price'
│
├── sort_direction (string): Sort direction, default is 'desc'
│    Options: 'asc' (ascending), 'desc' (descending)
│    Example: sort_direction='asc' (cheapest first)
│
├── mls_only (True/False): If set, fetches only MLS listings (mainly applicable to 'sold' listings)
│
├── foreclosure (True/False): If set, fetches only foreclosures
│
├── proxy (string): In format 'http://user:pass@host:port'
│
├── extra_property_data (True/False): Default False. One extra request per 20 homes. Adds schools, tax history,
│    assessed value, price history, original list price, buyer's agent (sold), median rent, insurance / tax rates.
│    Set to False for faster, larger pulls.
│
├── exclude_pending (True/False): If set, excludes 'pending' properties from the 'for_sale' results unless listing_type is 'pending'
│
├── limit (integer | None): Limit the number of properties to fetch. Default 10000. None (or more than 10,000)
│    collects everything by splitting the search automatically (listing type, price bands, sold-date ranges).
│
├── offset (integer): Starting position for pagination within one 10,000-result window. Use with limit to fetch
│    results in chunks; can't be combined with limit=None.
│
├── mls_status (str | list[str]): Keep listings whose MLS status contains any of these values (case-insensitive)
│    Example: mls_status=["expired", "withdrawn"] with listing_type="off_market"
│
├── open_house (True/False): Only return listings with an upcoming open house
│
├── open_house_from, open_house_to (date | datetime | "YYYY-MM-DD"): Only return listings with an open house in this window
│    Example: open_house_from="2026-11-28", open_house_to="2026-11-29"
│
├── parallel (True/False): Controls pagination strategy. Default is True (up to 4 pages at a time). Set to False for sequential fetching with early termination (gentler on rate limits, good for narrow time windows).
│
Feature / keyword matching (client-side; adds matched_features, matched_keywords, feature_evidence columns)
├── features (str | list[str]): Named features, e.g. ["cul_de_sac", "corner_lot", "pool"] - see list_features()
├── nearby (str | list[str]): Land categories: farms_and_ranches, hunting, timberland, undeveloped, recreational,
│    commercial, horse, homesite, house, lakefront, riverfront, oceanfront, waterfront
├── keywords (str | list[str]): Free text, e.g. ["cul de sac", "seawall"]
├── match_mode ("any" | "all"): Within each group, match any term (default) or all terms. Groups are AND-ed.
│
Opt-in extra data (False by default; batched extra requests for the returned properties)
├── include_property_history (True/False): Same as extra_property_data=True (history, original price, buyer agent, ...)
├── include_environmental_risk (True/False): Flood, wildfire, heat, wind, air risk; FEMA zone; noise
├── include_insurance (True/False): Homeowner's insurance estimate, tax/insurance rates, flood/fire quotes
├── include_market_stats (True/False): Rent estimate, neighborhood and ZIP medians
│
Real distances (OpenStreetMap; adds <aspect>_ft and <aspect>_name columns)
├── near (dict | list | str): Keep listings within a distance of every aspect, e.g. {"cul_de_sac": "300 ft"}
├── far_from (dict | list | str): Keep listings with no such feature within the distance, e.g. {"power_line": 500}
├── overpass_url (string): Another Overpass API endpoint
│
Steady request rate
└── requests_per_second (float | None): Extra shared rate limit for Realtor.com, default None (off)
```

### Property Schema
```plaintext
Property
├── Basic Information:
│ ├── property_url
│ ├── property_id
│ ├── listing_id
│ ├── mls
│ ├── mls_id
│ ├── mls_status
│ ├── status
│ └── permalink

├── Address Details (Pydantic/Raw):
│ ├── street
│ ├── unit
│ ├── city
│ ├── state
│ ├── zip_code
│ └── formatted_address*  # Computed field

├── Property Description:
│ ├── style
│ ├── beds
│ ├── full_baths
│ ├── half_baths
│ ├── sqft
│ ├── year_built
│ ├── stories
│ ├── garage
│ ├── lot_sqft
│ ├── text  # Full description text
│ └── type

├── Property Listing Details:
│ ├── days_on_mls
│ ├── list_price
│ ├── list_price_min
│ ├── list_price_max
│ ├── list_date  # datetime (full timestamp: YYYY-MM-DD HH:MM:SS)
│ ├── pending_date  # datetime (full timestamp: YYYY-MM-DD HH:MM:SS)
│ ├── sold_price
│ ├── last_sold_date  # datetime (full timestamp: YYYY-MM-DD HH:MM:SS)
│ ├── last_status_change_date  # datetime (full timestamp: YYYY-MM-DD HH:MM:SS)
│ ├── last_update_date  # datetime (full timestamp: YYYY-MM-DD HH:MM:SS)
│ ├── last_sold_price
│ ├── price_per_sqft
│ ├── new_construction
│ ├── hoa_fee
│ ├── monthly_fees  # List of fees
│ ├── one_time_fees  # List of fees
│ └── estimated_value

├── Price Changes:
│ ├── previous_list_price  # list price before the last change
│ ├── original_list_price  # price the current listing started at (extra_property_data)
│ ├── last_price_change_amount  # negative = price cut
│ ├── last_price_change_date
│ ├── price_reduced_amount
│ └── property_history  # listed / price changed / sold events (extra_property_data)

├── Costs and Area Stats (extra_property_data):
│ ├── insurance_rate  # yearly, share of price (0.0099 = 0.99%)
│ ├── monthly_home_insurance
│ ├── property_tax_rate
│ ├── neighborhood_median_rent
│ └── zip_median_rent

├── Tax Information:
│ ├── tax_assessed_value
│ └── tax_history  # List with years, amounts, assessments

├── Location Details:
│ ├── latitude
│ ├── longitude
│ ├── neighborhoods
│ ├── county
│ ├── fips_code
│ ├── parcel_number
│ └── nearby_schools

├── Feature Matching (when features / nearby / keywords are used):
│ ├── matched_features
│ ├── matched_keywords
│ └── feature_evidence  # why it matched (tag, description snippet, street, ...)

├── Property History (include_property_history=True = extra_property_data=True):
│ └── see "Price Changes" and "Costs and Area Stats" above

├── Environmental Risk (include_environmental_risk=True):
│ ├── flood_factor_score / flood_factor_severity
│ ├── flood_fema_zone
│ ├── flood_insurance_requirement
│ ├── fire_factor_score / fire_factor_severity
│ ├── heat_factor_score / heat_factor_severity
│ ├── wind_factor_score / wind_factor_severity
│ ├── air_factor_score / air_factor_severity
│ ├── noise_score
│ └── environmental_risk_url

├── Insurance (include_insurance=True):
│ ├── estimated_monthly_payment
│ ├── principal_and_interest_monthly / hoa_monthly / mortgage_insurance_monthly
│ ├── monthly_home_insurance / insurance_rate / property_tax_rate  # the core's columns, filled when empty
│ ├── property_tax_monthly
│ ├── mortgage_rate / loan_type / loan_term_years
│ ├── loan_amount / down_payment
│ ├── closing_cost / closing_cost_rate / due_at_close
│ └── flood_insurance_quotes / fire_insurance_quotes

├── Market Stats (include_market_stats=True):
│ ├── estimated_rent / estimated_rent_low / estimated_rent_high
│ ├── neighborhood_median_listing_price / _sold_price / _price_per_sqft / _days_on_market
│ ├── zip_median_listing_price / zip_median_sold_price
│ └── neighborhood_median_rent / zip_median_rent  # the core's columns, filled when empty

├── Nearby Features (near / far_from / add_nearby):
│ ├── <aspect>_ft  # e.g. cul_de_sac_ft: feet to the nearest one (None = none within the radius)
│ └── <aspect>_name  # e.g. cul_de_sac_name: its OpenStreetMap name

├── Place Types (add_place_types / get_cities(place_type=True)):
│ ├── place_type  # city / town / village / hamlet (OpenStreetMap)
│ ├── municipal_type  # legal type of the municipal boundary
│ ├── incorporated
│ └── population

├── Agent/Broker/Office Info (Pydantic/Raw):
│ ├── agent_uuid
│ ├── agent_name  
│ ├── agent_email
│ ├── agent_phone
│ ├── agent_state_license
│ ├── broker_uuid
│ ├── broker_name
│ ├── office_uuid
│ ├── office_name
│ ├── office_email
│ ├── office_phones
│ ├── buyer_agent_id / buyer_agent_name / buyer_agent_email / buyer_agent_phones  # sold homes (extra_property_data)
│ ├── buyer_agent_mls_set / buyer_agent_nrds_id
│ ├── buyer_broker_name
│ └── buyer_office_name

├── Additional Fields (Pydantic/Raw only):
│ ├── tags  # Property tags/features (also a DataFrame column)
│ ├── flags  # Status flags (foreclosure, etc)
│ ├── photos  # All property photos
│ ├── primary_photo
│ ├── alt_photos
│ ├── open_houses  # List of open house events
│ ├── units  # For multi-family properties
│ ├── pet_policy
│ ├── parking
│ ├── terms  # Listing terms
│ ├── current_estimates  # Platform estimates with sources
│ └── estimates  # Historical estimates

* Only available when using return_type='pydantic'
```

### Exceptions and warnings
The following may be raised when using HomeHarvest:

- `InvalidListingType`: valid options are `for_sale`, `for_rent`, `sold`, `pending`, `off_market`, `new_community`, `other`, `ready_to_build`.
- `InvalidDate`: a date is not in ISO format (e.g. `2025-01-20` or `2025-01-20T14:30:00`), or the end is before the start.
- `AuthenticationError`: the data source answered 403 Forbidden on the first request (you may be blocked; wait, or use a proxy).
- `RateLimitError`: still rate limited (429) after retries.
- `NetworkError`: a request could not be completed (connection, timeout or proxy error) after retries. `HTTPStatusError` (a kind of `NetworkError`) means the data source kept answering with a server error (5xx). Both are `OSError`s.
- `ValueError` - e.g. an unknown `features` / `nearby` / `near` value (the message suggests the closest match).
- `OverpassError` - the OpenStreetMap Overpass API kept failing (busy server); try later or set `overpass_url`.

`HomeHarvestWarning` (a `UserWarning`) is shown when results are incomplete, for example when a later page or some extra property details could not be fetched. You still get everything that was fetched. To turn warnings into errors:

```py
import warnings
from homeharvest import HomeHarvestWarning
warnings.simplefilter("error", HomeHarvestWarning)
```

If an opt-in `include_*` request fails, the search results are still returned (without that data) and a
`HomeHarvestWarning` explains what went wrong.

### Limitations
- Feature / keyword / category matching uses what the listing says (tags, feature details, description), so a
  listing that never mentions a cul-de-sac won't match `cul_de_sac`. `likely_cul_de_sac` widens it with street names,
  and `near={"cul_de_sac": ...}` measures real distances instead (as complete as OpenStreetMap's map data).
- Realtor.com does not list For Sale By Owner (FSBO) properties.
- Expired listings depend on the MLS status Realtor.com keeps for off-market properties.
