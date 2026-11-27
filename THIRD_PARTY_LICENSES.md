# Third-party licenses

## us-atlas 3.0.1 (US state boundaries)

`skills/chart-design/assets/geo/us-states.json` is derived by `scripts/build-geo.py` from
`states-albers-10m.json` in [us-atlas](https://github.com/topojson/us-atlas) 3.0.1
(fetched from `https://cdn.jsdelivr.net/npm/us-atlas@3.0.1/states-albers-10m.json`).
The geometry is pre-projected with `d3.geoAlbersUsa().scale(1300).translate([487.5, 305])`.

```
Copyright 2013-2019 Michael Bostock

Permission to use, copy, modify, and/or distribute this software for any purpose
with or without fee is hereby granted, provided that the above copyright notice
and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH
REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND
FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT,
INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS
OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER
TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF
THIS SOFTWARE.
```

## US Census Bureau cartographic boundary files

us-atlas is built from the U.S. Census Bureau's cartographic boundary shapefiles
(1:10,000,000, `cb_2017_us_state_10m`). Works of the U.S. federal government are in
the public domain in the United States (17 U.S.C. § 105).
Source: https://www.census.gov/geographies/mapping-files/time-series/geo/carto-boundary-file.html

## d3-geo (projection math)

`skills/chart-design/scripts/chartkit/types/_geo.py` reimplements the
`geoAlbersUsa` / `geoConicEqualArea` projection formulas from
[d3-geo](https://github.com/d3/d3-geo) (ISC, Copyright 2010-2022 Mike Bostock),
under the same ISC terms as above.
