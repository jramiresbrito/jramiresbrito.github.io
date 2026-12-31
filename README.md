# A city built from my year of code

[jramiresbrito.github.io](https://jramiresbrito.github.io) and the banner of [my GitHub profile](https://github.com/jramiresbrito) are the same pixel street in Belo Horizonte, drawn from public data.

![The city at night](city-night.svg)

| In the picture | What it is |
|---|---|
| A building | One week of my last year on GitHub. A busier week is taller. |
| The lit floors at the top | The days of that week with work on them. |
| The shops | Doors to my work. On the profile, each shop is its own image with its own link. |
| The light board | The titles of my newest articles, read from the RSS feed of [joaoramires.xyz](https://joaoramires.xyz/writing/). |
| The guest tower | One window for each visitor who [asked for one](https://github.com/jramiresbrito/jramiresbrito.github.io/issues/new?template=window.md&title=Light+my+window). |
| The church, the obelisk, the orange phone booth | São Francisco de Assis in Pampulha, the Pirulito of Praça Sete and an orelhão. |

## How it works

`scripts/city.py` has no dependencies. It reads the contribution calendar that every visitor of my profile sees, without a token, and draws the city as rectangles grouped by color. It writes the whole picture, the pieces for the profile (`profile/`), and the city inside `index.html`. The same data always gives the same city.

A README cannot run code, so the profile's street is cut into pieces. Each piece is an SVG with a night and a day version, and the widths add up to exactly 100%.

GitHub Actions rebuilds everything every six hours, and when a visitor asks for a window. If GitHub or the feed does not answer, the last saved data stays.

```bash
python3 scripts/test_city.py        # offline tests
python3 scripts/city.py             # read the data and draw
python3 scripts/city.py --offline   # draw again from the saved data
```

To make your own, change `USER`, `FEED`, `SHOPS` and the words on the sign in `scripts/city.py`.

My Pokémon Gold mods moved to [mods.joaoramires.xyz](https://mods.joaoramires.xyz).
