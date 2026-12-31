# New Year nameplate

Use Python 3.12 with the dependencies in [the train requirements](../trains/requirements.txt). Run from the repository root.

```sh
python new-year/generate.py JOY --year 2027 --output parts
```

Use up to ten letters A–Z including an O. The first O holds the mirror tiles. Overall width is limited to 224 mm.

Select all four STL files at once and import as one multipart object in millimeters. Keep the shared coordinates and print flat with Midnight on the bed. Assign contrasting PLA colors to Pearl (letters and reflections), Gold (year, stars, rim and tiles), Silver (mirrors) and Midnight (body). The face starts at 18.4 mm and ends at 19.2 mm. Use 0.20 mm layers, three walls and no supports. Inspect the slice for each custom name before printing.

For a custom 40 mm ball, import `crystal_ball(x, y)` from [constellation.py](constellation.py). It returns a Shapely region of highlights in millimeters. Subtract it from the blue disk and use it as the white inlay at the same height. Three sizes of discs are inspired by the [2027 Times Square crystal announcement](https://timessquarenyc.org/news-and-press-releases/waterford-unveils-2027-crystal-designs-for-times-square-new-years-eve-ball).
