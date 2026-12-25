# Veloce: World Sprint

Browser racing game. Seven cars, three real places: the SS163 cliff road near Amalfi, the Tel Aviv seafront, and the streets around Tokyo Tower.

The site is served straight from this folder. `index.html` and `js/` are build output; `a/` holds the assets (cars, cities, textures, skies); `source/` is the code. Hosting needs nothing but static files.

## Change something and rebuild

    cd source
    npm install
    npm run dev      # local preview
    npm run build    # rewrites ../index.html and ../js

| File in `source/src` | What it does |
| --- | --- |
| `main.js` | Menus, garage, race rules, cameras, HUD |
| `physics.js` | Player handling, driving help, rivals, contact |
| `car.js`, `paint.js` | Car line-up and stats, paint finishes, liveries |
| `world.js` | Builds each city: buildings, ground, road, plants, sea, landmarks |
| `track.js` | Centreline, racing line |
| `render.js`, `gfx.js` | Lighting, reflections, bloom, colour, atmosphere |
| `fx.js`, `audio.js` | Smoke, tyre marks, rain, engine and tyre sound |

`source/tools` has the scripts that turned map data and downloaded car models into the files in `a/`. They need their inputs downloaded first and are kept for reference.

## Old version

The first Veloce is in `legacy/` and on the branch `v1-original`.

## Licences

See `credits.html`. The map data, the Tokyo city model and several cars need that page to stay reachable from the game. The adapted Porsche 911 model is CC BY-SA 4.0. The Sketchfab Standard cars may be used in the game but not handed out as separate models.
