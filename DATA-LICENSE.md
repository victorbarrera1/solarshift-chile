# Weather data licence and attribution (separate from code)

The `data/*.json` files contain historical hourly shortwave radiation (GHI) retrieved from the Open-Meteo Historical Weather API, using the ERA5 model for the recorded coordinates and dates. The files also contain API response metadata and the retrieval timestamp. This is weather data, not original SolarShift code.

Open-Meteo states that the underlying open weather data is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0), which requires appropriate credit and indication of modifications. Open-Meteo also distinguishes data licensing from API service terms. Its free/open-access API tier is for non-commercial use. The bundled files were retrieved for this non-commercial prototype without a key or paid service. This does not grant commercial API access.

Suggested attribution: “Weather data by Open-Meteo, based on ERA5 reanalysis from ECMWF, CC BY 4.0. Hourly shortwave-radiation data was converted into synthetic PV output for this demo.”

Sources checked for this prototype:

- [Open-Meteo Historical Weather API documentation](https://open-meteo.com/en/docs/historical-weather-api)
- [Open-Meteo pricing and free-tier terms](https://open-meteo.com/en/pricing)
- [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/)
- ERA5: Hersbach et al. (2023), [ERA5 hourly data on single levels from 1940 to present](https://doi.org/10.24381/cds.adbb2d47), ECMWF.

This project is not legal advice. API terms can change; review current terms for any reuse beyond this local prototype.
