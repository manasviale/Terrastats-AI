def get_top_languages(client, limit: int):
    return client.query(
        """
        SELECT language, speaker_count, area_name
        FROM demo_analytics.demo_language_statistics
        WHERE upper(trim(area_name)) = 'INDIA'
          AND toUInt32(language_code) % 1000 = 0
        ORDER BY speaker_count DESC
        LIMIT {limit:UInt32}
        """,
        parameters={"limit": limit},
    )


def get_top_countries(client, codes: list[str], limit: int, order: str = "desc"):
    sort_order = "ASC" if order == "asc" else "DESC"
    query = f"""
        SELECT country_name, population, year
        FROM demo_analytics.demo_country_population
        WHERE country_code IN (
            SELECT arrayJoin({{codes:Array(String)}})
        )
        ORDER BY population {sort_order}
        LIMIT {{limit:UInt32}}
    """
    return client.query(
        query,
        parameters={
            "codes": codes,
            "limit": limit,
        },
    )


def get_country_population(client, entity: str):
    return client.query(
        """
        SELECT country_name, population, year
        FROM demo_analytics.demo_country_population
        WHERE upper(trim(country_name)) = upper(trim({entity:String}))
           OR upper(trim(country_code)) = upper(trim({entity:String}))
        LIMIT 1
        """,
        parameters={"entity": entity},
    )


def get_state_languages(client, entity: str, limit: int):
    return client.query(
        """
        SELECT language, speaker_count, area_name
        FROM demo_analytics.demo_language_statistics
        WHERE upper(trim(area_name)) = upper(trim({entity:String}))
          AND toUInt32(language_code) % 1000 = 0
        ORDER BY speaker_count DESC
        LIMIT {limit:UInt32}
        """,
        parameters={
            "entity": entity,
            "limit": limit,
        },
    )


def get_language_speakers(client, entity: str, limit: int):
    return client.query(
        """
        SELECT language, speaker_count, area_name
        FROM demo_analytics.demo_language_statistics
        WHERE upper(trim(area_name)) = 'INDIA'
          AND upper(trim(language)) = upper(trim({entity:String}))
        ORDER BY speaker_count DESC
        LIMIT {limit:UInt32}
        """,
        parameters={
            "entity": entity,
            "limit": limit,
        },
    )
