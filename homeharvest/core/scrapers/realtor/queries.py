_SEARCH_HOMES_DATA_BASE = """{
    pending_date
    listing_id
    property_id
    href
    permalink
    list_date
    status
    mls_status
    last_sold_price
    last_sold_date
    last_status_change_date
    last_update_date
    list_price
    list_price_max
    list_price_min
    price_per_sqft
    last_price_change_amount
    last_price_change_date
    tags
    open_houses {
        start_date
        end_date
        description
        time_zone
        dst
        href
        methods
    }
    details {
        category
        text
        parent_category
    }
    pet_policy {
        cats
        dogs
        dogs_small
        dogs_large
    }
    units {
        availability {
          date
        }
        description {
          baths_consolidated
          baths
          beds
          sqft
        }
        photos(https: true) {
            title
            href
            tags {
                label
            }
        }
        list_price
    }
    flags {
        is_contingent
        is_pending
        is_new_construction
    }
    description {
        type
        sqft
        beds
        baths_full
        baths_half
        lot_sqft
        year_built
        garage
        name
        stories
        text
    }
    source {
        id
        listing_id
    }
    hoa {
        fee
    }
    location {
        address {
            street_direction
            street_number
            street_name
            street_suffix
            line
            unit
            city
            state_code
            postal_code
            coordinate {
                lon
                lat
            }
        }
        county {
            name
            fips_code
        }
        neighborhoods {
            name
        }
    }
    tax_record {
        cl_id
        public_record_id
        last_update_date
        apn
        tax_parcel_id
    }
    primary_photo(https: true) {
        href
    }
    photos(https: true) {
        title
        href
        tags {
            label
        }
    }
    advertisers {
        email
        broker {
            name
            fulfillment_id
        }
        type
        name
        fulfillment_id
        builder {
            name
            fulfillment_id
        }
        phones {
            ext
            primary
            type
            number
        }
        office {
            name
            email
            fulfillment_id
            href
            phones {
                number
                type
                primary
                ext
            }
            mls_set
        }
        mls_set
        nrds_id
        state_license
    }
    """


# Fields that only exist on the Home (detail) type. Fetched for extra_property_data
# (in batches, see RealtorScraper.get_bulk_prop_details) and for single-address lookups.
EXTRA_PROPERTY_FIELDS = """
    property_id
    nearbySchools: nearby_schools(radius: 5.0, limit_per_level: 3) {
        schools { district { name } }
    }
    monthly_fees {
        description
        display_amount
    }
    one_time_fees {
        description
        display_amount
    }
    popularity {
        periods {
            clicks_total
            views_total
            dwell_time_mean
            dwell_time_median
            leads_total
            shares_total
            saves_total
            last_n_days
        }
    }
    location {
        parcel {
            parcel_id
        }
        neighborhoods {
            name
            geo_statistics(group_by: property_type) {
                housing_market {
                    median_rent_price
                }
            }
        }
        postal_code {
            postal_code
            geo_statistics(group_by: property_type) {
                housing_market {
                    median_rent_price
                }
            }
        }
    }
    parking {
        unassigned_space_rent
        assigned_spaces_available
        description
        assigned_space_rent
    }
    terms {
        text
        category
    }
    taxHistory: tax_history { tax year assessment { building land total } }
    estimates {
        currentValues: current_values {
            source { type name }
            estimate
            estimateHigh: estimate_high
            estimateLow: estimate_low
            date
            isBestHomeValue: isbest_homevalue
        }
    }
    property_history {
        date
        event_name
        price
        price_change
        source_name
        source_listing_id
    }
    buyers {
        name
        email
        nrds_id
        fulfillment_id
        state_license
        mls_set
        type
        phones {
            number
            type
            primary
            ext
        }
        office {
            name
            fulfillment_id
        }
        broker {
            name
            fulfillment_id
        }
    }
    mortgage {
        insurance_rate
        property_tax_rate
        estimate {
            monthly_payment_details {
                type
                amount
            }
        }
    }
"""

#: Named fragment used by the batched detail query (keeps each request small).
EXTRA_PROPERTY_FRAGMENT = "fragment HomeExtraData on Home {%s}" % EXTRA_PROPERTY_FIELDS

HOMES_DATA = """%s
%s
}""" % (_SEARCH_HOMES_DATA_BASE, EXTRA_PROPERTY_FIELDS)

SEARCH_HOMES_DATA = """%s
price_reduced_amount
current_estimates {
    source {
        type
        name
    }
    estimate
    estimateHigh: estimate_high
    estimateLow: estimate_low
    date
    isBestHomeValue: isbest_homevalue
}
}""" % _SEARCH_HOMES_DATA_BASE

GENERAL_RESULTS_QUERY = """{
                            count
                            total
                            results %s
                        }""" % SEARCH_HOMES_DATA

SEARCH_SUGGESTIONS_QUERY = """query Search_suggestions($searchInput: SearchSuggestionsInput!) {
  search_suggestions(search_input: $searchInput) {
    geo_results {
      type
      text
      geo {
        _id
        _score
        mpr_id
        area_type
        city
        state_code
        state
        postal_code
        country
        lat
        lon
        county
        counties {
          name
          fips
          state_code
        }
        slug_id
        geo_id
        score
        name
        city_slug_id
        centroid {
          lat
          lon
        }
        county_needed_for_uniq
        street
        line
        school
        school_id
        school_district
        has_catchment
        university
        university_id
        neighborhood
        park
      }
    }
    no_matches
    has_results
    original_string
  }
}"""


# ---------------------------------------------------------------------------
# Fork: opt-in property detail enrichment
#
# These selections are only requested when the matching include_* flag is set
# on scrape_property(). They are fetched with aliased `home(property_id: ...)`
# queries in small batches, so the main search query is never affected.
# ---------------------------------------------------------------------------

_INSURANCE_QUOTE_FIELDS = """
    provider_name
    provider_url
    price
    min_price
    max_price
    home_coverage
    contents_coverage
    expires
"""

_HOUSING_MARKET_FIELDS = """
    geo_statistics {
        housing_market {
            median_rent_price
            median_listing_price
            median_sold_price
            median_price_per_sqft
            median_days_on_market
        }
    }
"""

#: Homeowner's insurance estimate + flood/fire insurance quotes (issue #121)
DETAIL_INSURANCE_FIELDS = """
    mortgage {
        insurance_rate
        property_tax_rate
        due_at_close
        closing_cost
        closing_cost_rate
        average_rates {
            rate
            loan_type { loan_id term display_name is_fixed is_va_loan }
        }
        estimate {
            monthly_payment
            total_payment
            loan_amount
            down_payment
            average_rate {
                rate
                loan_type { loan_id term display_name is_fixed is_va_loan }
            }
            monthly_payment_details {
                type
                amount
                display_name
            }
        }
    }
    local {
        flood {
            insurance_requirement
            insurance_rates { %s }
        }
        wildfire {
            insurance_rates { %s }
        }
    }
""" % (_INSURANCE_QUOTE_FIELDS, _INSURANCE_QUOTE_FIELDS)

#: Rent estimate + neighborhood / ZIP medians (issue #137)
DETAIL_MARKET_STATS_FIELDS = """
    rent_amount_model {
        value
        value_low
        value_high
    }
    location {
        neighborhoods {
            name
            %s
        }
        postal_code {
            postal_code
            %s
        }
    }
""" % (_HOUSING_MARKET_FIELDS, _HOUSING_MARKET_FIELDS)


#: First Street flood / fire / heat / wind / air risk factors and noise score
DETAIL_ENVIRONMENTAL_RISK_FIELDS = """
    local {
        flood {
            flood_factor_score
            flood_factor_severity
            flood_trend
            fema_zone
            insurance_requirement
            environmental_risk
            firststreet_url
        }
        wildfire {
            fire_factor_score
            fire_factor_severity
            fire_trend
            firststreet_url
        }
        heat {
            heat_factor_score
            heat_factor_severity
            heat_trend
            firststreet_url
        }
        wind {
            wind_factor_score
            wind_factor_severity
            wind_trend
            firststreet_url
        }
        air {
            air_factor_score
            air_factor_severity
            air_trend
            firststreet_url
        }
        noise {
            score
            noise_categories { type text }
        }
    }
"""


#: Fragment name used by the fork's opt-in detail query
OPT_IN_FRAGMENT_NAME = "HomeOptInData"


def build_property_details_query(property_ids: list[str], selections: list[str]) -> str:
    """One GraphQL document fetching the opt-in selections for many homes.

    Each home is aliased ``home_<property_id>`` and shares one named fragment, which keeps the
    request small (the API rejects large queries: "token limit reached").
    """
    body = "\n".join(selections)
    homes = " ".join(f'home_{pid}: home(property_id: "{pid}") {{ ...{OPT_IN_FRAGMENT_NAME} }}' for pid in property_ids)
    return f"query GetPropertyDetails {{ {homes} }} fragment {OPT_IN_FRAGMENT_NAME} on Home {{ property_id {body} }}"


#: Realtor.com aggregations used by homeharvest.locations (county / city / postal_code lists)
LOCATION_AGGREGATE_FIELDS = ("county", "city", "postal_code")


def build_location_aggregates_query(fields: list[str], statuses: list[str], size: int) -> str:
    for field in fields:
        if field not in LOCATION_AGGREGATE_FIELDS:
            raise ValueError(f"Unsupported aggregate field {field!r}")
    status_param = f"status: [{', '.join(statuses)}]" if statuses else ""
    return (
        "query GetLocationAggregates($search_location: SearchLocation) { "
        "home_search(query: { search_location: $search_location %s } limit: 1 "
        "aggregate: { field: [%s], size: %d }) { total aggregation } }"
        % (status_param, ", ".join(fields), int(size))
    )
