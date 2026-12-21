# Sources

## Think first

Fill in each blank yourself, in plain words, before you look at the
request. Your agent leaves this section alone.

Section 2, the Census API. The request must name:

- the dataset and year: ACS 5-year 
- the fields: Total Population, Median Household Income
- the places: California
- who is asking: Me

Section 3, the USAFacts connector. You expect the request to name:

- the source: Bureau of Labor Statistics
- the places: Los Angeles
- the years: 2020-2024

## Template

Leave this template as it is. Each source note is a copy of it, added
under "Source notes".

1. Which method did the pull use?
2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?
3. Why did this method fit this data?
4. Did the rows pass through your agent on the way to the file?
5. What did you compare to check the data, and what were the two
   values?

## Source notes

### Census API: California counties, population and median household income

1. Which method did the pull use?

   The Census Data API, called from a Python script
   (`workshop-03/pulls/census_counties.py`) run in the `.venv` virtual
   environment, with the key loaded from `.env`.

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: U.S. Census Bureau, American Community Survey 5-year
     estimates, 2020-2024 (vintage 2024, dataset `acs/acs5`).
     Variables `B01003_001E` (total population) and `B19013_001E`
     (median household income), for all 58 counties in California
     (state code 06).
   - URL: https://api.census.gov/data/2024/acs/acs5
   - Date pulled: 2026-12-20
   - Exact request (key replaced by KEY):

     ```
     https://api.census.gov/data/2024/acs/acs5?get=NAME,B01003_001E,B19013_001E&for=county:*&in=state:06&key=KEY
     ```

   - Script that made it, run from the repo root:
     `.venv/bin/python workshop-03/pulls/census_counties.py`.
     The script picks the newest `acs/acs5` vintage from
     https://api.census.gov/data.json. After a newer ACS 5-year
     release, it will request that year instead. To repeat this exact
     pull, use the 2024 request above.

3. Why did this method fit this data?
   The Census publishes these numbers through an API, so a script can
   ask for exactly the dataset, year, fields, and places it wants and
   save the answer straight to a file. The data goes from the Census
   to the CSV without passing through the AI agent, so nothing can be
   miscopied or made up on the way. The script is a saved copy of the
   request, so anyone can run the same pull again and get the same
   58 rows.

4. Did the rows pass through your agent on the way to the file?
   No. The script wrote the rows from the API straight to the CSV.
   The only things it printed, and so the only things the agent saw
   during the pull, were the request address with the key replaced by
   KEY and the line "Saved 58 rows." After the pull, the agent did
   read some rows when it checked the file: the header, Alameda,
   Alpine, Amador, Yolo, Yuba, and later Los Angeles County.

5. What did you compare to check the data, and what were the two
   values?
   I compared Los Angeles County (county 037) in
   workshop-03/data/census_counties.csv with the Census table B19013,
   2024 ACS 5-Year Estimates Detailed Tables, on data.census.gov
   (https://data.census.gov/table/ACSDT5Y2024.B19013?g=050XX00US06037).
   Median household income: $90,112 in my file and $90,112 in the
   Census table. They match. Population: 9,808,667 in my file and
   9,808,667 on data.census.gov. They match. 

### Firecrawl scrape: largest US public companies by revenue

1. Which method did the pull use?

   Firecrawl's scrape tool (`firecrawl_scrape`), markdown format, main
   content only, called by the agent through the Firecrawl MCP
   connector. It used 1 credit. Firecrawl saved the result to a file,
   so the agent copied it unchanged to
   `workshop-03/data/largest_companies_scrape.json`, and the script
   `workshop-03/pulls/largest_companies.py` turned the page's first
   table into `workshop-03/data/largest_companies.csv` (100 rows).

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: Wikipedia, "List of largest companies in the United
     States by revenue", first table: the 100 largest public
     companies by revenue in 2025 (mostly fiscal year 2024), which
     the page credits to the Fortune 500 list.
   - URL:
     https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue
   - Date pulled: 2026-12-20. Firecrawl reported `cacheState: hit`,
     so it served a copy it had stored earlier, not a live fetch. Its
     metadata gives `cachedAt: 2026-12-20T05:25:37.968Z`, and the
     page's own `dateModified` is 2026-05-15T13:37:11Z.
   - Revision permalink, from the "Retrieved from" line at the foot of
     the scraped page (revision 1354288064):
     https://en.wikipedia.org/w/index.php?title=List_of_largest_companies_in_the_United_States_by_revenue&oldid=1354288064
   - Exact request (Firecrawl scrape tool):

     ```
     firecrawl_scrape
       url: https://en.wikipedia.org/wiki/List_of_largest_companies_in_the_United_States_by_revenue
       formats: ["markdown"]
       onlyMainContent: true
     ```

     Firecrawl scrape ID: `01a296ba-2724-754b-8b4a-3140c96eb6dc`.
     The URL above is the live article, which can change at any time,
     so sending it again may not return the same rows. To repeat this
     exact pull, scrape the revision permalink instead, which always
     shows revision 1354288064. Then run, from the repo root:
     `.venv/bin/python workshop-03/pulls/largest_companies.py`.

3. Why did this method fit this data?
   This data is a table on a Wikipedia page, a page laid out for people to read, not an API that returns data for programs. Firecrawl's scrape tool fetches a page and returns it as text, here markdown, with the table in rows and columns a script can read. A short script then pulled the first table out of that text and saved it as a CSV, so no rows were retyped by hand. One page and one table made a single scrape the simplest fit.

4. Did the rows pass through your agent on the way to the file?
   Yes, partly. The agent called Firecrawl through the MCP connector, so the scrape result came back to the agent and not to a script. The result was too large to show, so Claude Code saved it to a file, and the agent copied that file into workshop-03/data/. The script then made the CSV from the copy, so no rows were retyped. But the agent did read rows while working: the table's header, Walmart, Amazon, UnitedHealth Group and Eli Lilly while it built and checked the CSV, and Meta Platforms when I asked for it.

5. What did you compare to check the data, and what were the two
   values?
   Meta's Revenue. It matched the revenue of $164,501 (USD millions)

### USAFacts connector: Los Angeles County monthly unemployment rate

1. Which method did the pull use?

   The USAFacts MCP connector, source `bls`, called by the agent:
   `searchSeries` to find the series ID, then `getSeriesData` for the
   observations. The connector returned the rows inline to the agent,
   which saved the response unchanged as
   `workshop-03/data/usafacts_unemployment_response.json`. The script
   `workshop-03/pulls/usafacts_unemployment.py` turned that file into
   `workshop-03/data/usafacts_unemployment.csv` (60 rows).

2. What is the source, its URL, the date, and the exact request that
   would repeat the pull?

   - Source: U.S. Bureau of Labor Statistics (publisher, as the
     connector's `_citation` gives it), Local Area Unemployment
     Statistics (survey `LA`). Series `LAUCN060370000000003`,
     "Unemployment Rate: Los Angeles County, CA (U)", not seasonally
     adjusted, monthly, January 2020 to December 2024.
   - URL (the citation's public URL):
     https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LAUCN060370000000003&years_option=specific_years&from_year=2020&to_year=2024
     The connector called https://api.bls.gov/publicAPI/v2/timeseries/data/
   - Date pulled: 2026-12-21 (the citation's `date_accessed`).
   - Exact request (USAFacts connector, source `bls`):

     ```
     searchSeries   {"query": "unemployment rate Los Angeles County", "survey": "la"}
     getSeriesData  {"seriesid": ["LAUCN060370000000003"], "startyear": "2020", "endyear": "2024", "catalog": true}
     ```

     Then run, from the repo root:
     `.venv/bin/python workshop-03/pulls/usafacts_unemployment.py`.
     BLS revises past months, so a later pull may differ slightly.
   - Disclaimer, from the citation: "This product uses the Bureau of
     Labor Statistics (BLS) Data API but is not endorsed or certified
     by BLS. BLS.gov cannot vouch for the data or analyses derived from
     these data after the data have been retrieved from BLS.gov."

3. Why did this method fit this data?
   This is a government statistic, a monthly BLS series, and the
   USAFacts connector is built to answer from government sources like
   BLS. It found the right series ID with `searchSeries` instead of
   leaving me to guess one, which BLS warns against, and it returned a
   citation naming the publisher, a public URL to check against, and
   the date accessed. I didn't have to write or run my own API script,
   and unlike a scraped web page, the data came from the agency's API
   and not from a page that anyone can edit.

4. Did the rows pass through your agent on the way to the file?
   Yes. The connector returned all 60 months inside its reply to the
   agent, not to a script or a saved file. The agent wrote that reply
   into workshop-03/data/usafacts_unemployment_response.json itself,
   and the script built the CSV from that copy. Of the three pulls,
   this one passed through the agent the most, which is why checking
   it against BLS matters.

5. What did you compare to check the data, and what were the two
   values?
   I compared the first five months, January to May 2020, in
   workshop-03/data/usafacts_unemployment.csv with the same months on
   the BLS page from the citation's public URL
   (https://data.bls.gov/pdq/SurveyOutputServlet?series_id=LAUCN060370000000003&years_option=specific_years&from_year=2020&to_year=2024).
   My file: 4.9, 4.8, 6.7, 16.8 and 18.9 percent. The BLS page showed
   the same five values. They match.

## Which method first

For the Bristol Farms question, which LA neighborhoods could support
another store, I would start with the Census Data API, called from a
Python script. Household income and population by census tract are
what the American Community Survey publishes. The request names the
dataset, year, fields and places, so anyone can send it again and get
the same rows, and the rows go straight from the Census to a file
without passing through the agent. My county pull already works, and
asking for every tract in Los Angeles County instead is a small change
to the places. Grocery store locations come second. LA County Public
Health's market inventory is an ArcGIS layer with its own query
service, so a script can pull it the same way. I would save Firecrawl
for data that exists only on a web page, because a page can change,
the rows pass through the agent, and the request is harder to repeat.

Key check (2026-12-20): workshop-03/pulls/check_key.py searched every file Git would commit (34, tracked and untracked) and every blob, commit and tag in the full Git history for the exact CENSUS_API_KEY value from .env, and found it nowhere.
