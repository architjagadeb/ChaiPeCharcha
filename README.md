<div align="center">

# Chai Pe Charcha ☕

**An interactive 3D chai tapri with seven cartoon netas. Tap one, hear the punchline.**

[**Open the tapri → thechaipecharcha.vercel.app**](https://thechaipecharcha.vercel.app)

<img src="docs/readme/tapri-night.jpg" alt="A roadside chai stall at night. Narendra Modi pours chai behind the counter, with six cartoon politicians on benches around a small table, a vegetable cart on the left and an auto on the right." width="100%">

</div>

Chai Pe Charcha is a political parody that runs in the browser. You are a customer at a roadside tea stall. Modi pours the chai, three ruling-side and three opposition politicians share the benches, and the street carries on behind them. Tap people and things to see what they do. There is nothing to install and no account to make, and it works on phones and computers.

The jokes are in Hinglish. The street, the stall and seven Indian cities were modelled in Blender with Python scripts, and those scripts are in this repo.

> [!IMPORTANT]
> **This is satire.** Every joke was written for this site. None of the lines are real quotes, and the jokes make no factual claims about real people. It is not affiliated with or endorsed by any politician or party, and the jokes go in every direction. The one exception is the [postcards](#postcards) on the auto ride: those are history, with their sources on the back.

## Contents

- [What you can do](#what-you-can-do)
- [How it is built](#how-it-is-built)
- [Run it locally](#run-it-locally)
- [Environment variables](#environment-variables)
- [Deploy](#deploy)
- [Project structure](#project-structure)
- [Change the content](#change-the-content)
- [Rebuild the 3D assets](#rebuild-the-3d-assets)
- [Privacy](#privacy)
- [Accessibility and fallbacks](#accessibility-and-fallbacks)
- [The story so far](#the-story-so-far)
- [Contributing](#contributing)
- [Credits and licence](#credits-and-licence)

## What you can do

| Tap this | And this happens |
|---|---|
| **A neta** | They react and say a line on the radio at the bottom. Modi pours a glass of chai. |
| **The dog** | Dharampal wanders in, sleeps by the table and answers when patted. |
| **The newspaper** | Opens today's *टपरी समाचार*. |
| **The vegetable seller** | Starts a debate. On an upright phone, use the **बहस** sign at the left edge. |
| **The auto** | Wakes the driver for a ride from Kashmir to Kanyakumari. On an upright phone, use the **ऑटो** sign at the right edge. |
| **The radio** | Plays a YouTube playlist of Hindi songs. |
| **The buttons at the top right** | Change the time of day, or turn the street sound on. |

### The people

| Seat | Who |
|---|---|
| Behind the counter | Narendra Modi |
| Left bench | Ravi Kishan, Nirmala Sitharaman, Nitin Gadkari |
| Right bench | Akhilesh Yadav, Mamata Banerjee, Rahul Gandhi |

When nobody has been tapped for a while, the radio fills in with tapri gossip and "Aaj ka offer". The politicians' lines are text only. They have no voices, by design.

### Three times of day

Night, a rainy evening and a winter morning. Each has its own baked lighting, weather and sound, and the site remembers your choice.

| Rainy evening | Winter morning |
|---|---|
| <img src="docs/readme/tapri-rain.jpg" alt="The tapri in the rain, with blue tarpaulins over the benches and reflections on the wet road"> | <img src="docs/readme/tapri-winter.jpg" alt="The tapri on a misty winter morning in low sunlight"> |

### A street that stays busy

- A scooter goes past, and an Alto tears through with its flag flying and its song on.
- The **Kursi Bachao Party**'s rally van makes promises over a loudspeaker. The party is made up, and its candidate is a chair.
- The shopkeeper argues with his customers, and the shop's tube light is about to give up.
- Street sound is off until you turn it on. Rain, crickets, traffic, horns and thunder are generated in code with the Web Audio API.
- The street's invented people, such as the auto driver, the vegetable seller and the rally van, have recorded voices.

### Auto ride: Kashmir to Kanyakumari

Seven stops, each with its own landmark, weather, traffic, song and story. Tunnels join the cities and hide the loading. The fare is announced at the end.

| | |
|---|---|
| <img src="docs/readme/ride-srinagar.jpg" alt="Snow at Dal Lake, seen from the back seat of the auto"><br>**1. Srinagar**, Dal Lake in the snow | <img src="docs/readme/ride-delhi.jpg" alt="India Gate at the end of a bazaar lane in smog"><br>**2. Delhi**, India Gate at a smoggy sunrise |
| <img src="docs/readme/ride-lucknow.jpg" alt="Rumi Darwaza with kebab and paan shops"><br>**3. Lucknow**, Rumi Darwaza, tongas and kites | <img src="docs/readme/ride-kolkata.jpg" alt="Howrah Bridge lit up at dusk"><br>**4. Kolkata**, Howrah Bridge, trams and ferries |
| <img src="docs/readme/ride-mumbai.jpg" alt="Mumbai in the monsoon, with a wet road"><br>**5. Mumbai**, Marine Drive in the monsoon, with the Gateway of India | <img src="docs/readme/ride-bengaluru.jpg" alt="Vidhana Soudha at night behind a traffic jam"><br>**6. Bengaluru**, Vidhana Soudha and a traffic jam |
| <img src="docs/readme/ride-kanyakumari.jpg" alt="Sunset over the sea at Kanyakumari"><br>**7. Kanyakumari**, sunset where three seas meet | |

### Postcards

At Srinagar, Delhi and Lucknow the street turns black and white, and a painted page opens over it: Kashmiri papier-mâché, Old Delhi's tiles, kites and rooftops, or Lucknow's chikan embroidery and Rumi Darwaza. A red thread leads through three postcards: 1947, 1990 and 2024 in Kashmir, 1984, 2020 and 2026 in Delhi, and 1995, 2010 and 2020 in Lucknow. Turn each one over to read what happened and who was responsible, then tap anywhere and the thread runs on to the next. The other cities do not have postcards yet.

### बहस मंडी: debate the vegetable seller

<img src="docs/readme/debate.jpg" alt="The vegetable seller at his cart, with a slate showing a debate between Vikas and Paryavaran" width="720">

Pick one of six topics and a side, and he takes the other. You get five arguments, then a verdict and a vegetable as your prize. The prize depends on how you argued, not on what you stand for.

| Topic | Sides |
|---|---|
| Welfare | Muft yojana / Naukri |
| Jobs | Sarkari / Private |
| Government | Ek neta / Gathbandhan |
| Economy | Samajwad / Poonjiwad |
| Politics | Parivar / Kabiliyat |
| Growth | Vikas / Paryavaran |

His jokes are all written by hand. An AI model writes one short sentence that answers your point and picks the joke that follows best. If the AI is unavailable, he uses the written lines alone and the debate still works.

### टपरी समाचार: the newspaper

There are seven front pages, one a day, then round again.

<img src="docs/readme/newspaper.jpg" alt="The front page of Tapri Samachar: a chair has resigned" width="720">

### Made for phones too

<img src="docs/readme/phone.jpg" alt="The upright phone layout, with the benches staggered in rows and signs for the debate and the auto at the edges" width="260">

Upright phones get their own arrangement of the stall, benches and camera, with half-size textures to save memory.

## How it is built

| Part | Tools |
|---|---|
| Interface | React 19, TypeScript, plain CSS |
| 3D | Three.js with React Three Fiber, custom shaders for rain, mist, sky and sea |
| Build | Vite |
| Modelling and baking | Blender, driven by Python scripts |
| Asset packing | meshopt for geometry, WebP for textures |
| Hosting | Vercel, with two serverless functions |
| Visitor count and debate state | Upstash Redis |
| Debate AI | `openai/gpt-oss-120b` on Groq |
| Recorded voices | Sarvam `bulbul:v3`, made ahead of time by a script |
| Music | YouTube's embedded player |
| Analytics | Vercel Web Analytics |

```mermaid
flowchart LR
  subgraph Offline["Made ahead of time"]
    B["Blender scripts<br/>blender/"] --> P["GLB and WebP files<br/>web/public/"]
    V["make-voices.mjs"] --> P
  end
  subgraph Browser
    A["React app"] --> S["Three.js scene"]
    A --> W["Web Audio street sound"]
  end
  subgraph Vercel["Vercel functions"]
    C["/api/visits"]
    D["/api/debate"]
  end
  P --> S
  P --> W
  A --> C --> R[("Redis")]
  A --> D --> R
  D --> G["Groq"]
  A --> Y["YouTube player"]
```

A few choices that shape the code:

- **The light is baked.** Blender works out the lighting for the street, stall and cities and saves it into textures, so the browser does not have to. The characters are lit live.
- **One vehicle at a time.** A single timetable in `web/src/config/traffic.ts` runs all the traffic past the tapri, so nothing collides.
- **On the ride, the auto stands still.** The country slides past it.
- **The loading screen waits for the whole tapri.** If nothing new arrives for 20 seconds, it opens with what it has.
- **The AI is kept on a short lead.** The server limits its length and turns, and rejects replies that name real politicians or parties. Messages that suggest someone is in distress skip the jokes and get the Tele-MANAS helpline number, 14416.

## Run it locally

You need [Node.js](https://nodejs.org) 22.12 or newer (Vite also accepts 20.19+) and a browser with WebGL 2.

```bash
git clone --depth 1 https://github.com/architjagadeb/ChaiPeCharcha.git
cd ChaiPeCharcha/web
npm install
npm run dev
```

Then open the address Vite prints, usually `http://localhost:5173`. The repo holds about 130 MB of models and textures, so `--depth 1` saves some time.

No keys are needed. In development, the visitor count and debate state live in memory, and the vegetable seller uses his written lines.

| Command | What it does |
|---|---|
| `npm run dev` | Development server, with local stand-ins for both API functions |
| `npm run build` | Checks types, then builds to `web/dist` |
| `npm run preview` | Serves the build. The API functions are not included, so there is no visitor count or AI |

## Environment variables

All are optional. For local work, put them in `web/.env.local`, which git ignores.

| Variable | Used by | Without it |
|---|---|---|
| `GROQ_API_KEY` | AI replies in the debate | He uses the written lines |
| `KV_REST_API_URL` and `KV_REST_API_TOKEN` | Visitor count and debate, on Vercel | The count is hidden and the debate uses written lines |
| `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN` | Other names accepted for the same two | |
| `SITE_URL` | The address in link previews, at build time | `https://thechaipecharcha.vercel.app` |
| `SARVAM_API_KEY` | `make-voices.mjs` only | Existing recordings keep working |
| `DEBATE=echo` | Local testing of the AI debate screen without a key | |
| `BLENDER` | Path to Blender for `shrink-models.mjs` | The standard macOS path |

## Deploy

1. Import the repo into [Vercel](https://vercel.com) and set **Root Directory** to `web`.
2. For the visitor count, connect an Upstash Redis store under **Storage**. It sets the `KV_*` variables itself.
3. For AI debates, add `GROQ_API_KEY`. This needs the Redis store too.
4. Set `SITE_URL` to your own address, so shared links show the right preview.

The debate has daily limits to stay inside a free plan: 3 AI debates per browser, 6 per network and 200 in all. They are set in `web/src/config/debate.ts` and `web/api/_debate.js`.

## Project structure

```text
ChaiPeCharcha/
├── web/                    The website
│   ├── api/                Vercel functions: visits, debate
│   ├── public/             What the browser downloads
│   │   ├── models/         Characters, full size and phone size (_s)
│   │   ├── street/         The tapri and its street, for each time of day
│   │   ├── ride/           The seven cities, the auto and the traffic
│   │   ├── postcards/      Postcards and their page, a folder per city
│   │   ├── fonts/          Handwriting on the postcards
│   │   └── voices/         Recorded lines
│   ├── src/
│   │   ├── config/         Lines, characters, stops, songs, timetables
│   │   ├── scene/          Everything in 3D; ride/ holds the auto ride
│   │   ├── ui/             Radio, newspaper, debate, ride card, loader
│   │   └── audio/          Street sound and voices
│   ├── scripts/            Model packing and voice recording
│   ├── model-originals/    Characters before packing
│   └── model-backups/      Earlier versions of the characters
├── blender/
│   ├── street/             Builds and bakes the tapri and its street
│   ├── ride/               Builds and bakes the cities, auto and traffic
│   └── postcards/          Scenes under the postcards
├── art/                    Drawing and painting scripts for the postcards
└── docs/                   Early design notes and screenshots
```

## Change the content

Most of the writing is in `web/src/config`, away from the 3D code.

| To change | Edit |
|---|---|
| What the netas, gossip, offers, dog and rally van say | `tapriTalk.ts` |
| Each character's first line, look and seat | `characters.ts` |
| Newspaper front pages | `akhbaar.ts` |
| Debate topics and the seller's lines | `debateTopics.js` |
| Ride stops, stories and songs | `ride.ts` |
| Postcards: their text and sources | `postcards.ts` |
| Radio playlist | `radio.ts` |
| Lighting and weather for each time of day | `scenes.ts` |
| When vehicles pass | `traffic.ts` |

Keep radio lines under 70 characters so they fit.

**Voices follow the text.** A recording is named after the exact line, so a changed line goes silent until it is recorded again. Add its spoken form to `web/scripts/spoken.mjs`, then run this from `web/` on macOS with Node 22.18 or newer:

```bash
node --env-file=.env.local scripts/make-voices.mjs
```

It records only what is new, and removes recordings of lines that are gone.

## Rebuild the 3D assets

You only need this to change the models. The finished files are already in `web/public`. The scripts were made with Blender 5.3 on macOS. Run `npm install` in `web/` first, and use the full path to Blender if `blender` is not on your `PATH`.

**The tapri and its street**, from `blender/street`:

```bash
blender -b --factory-startup -P bake.py                          # street at night
blender -b --factory-startup -P bake.py -- --rain                # rainy evening; or --winter
blender -b --factory-startup -P bake.py -- --stall desktop       # stall and paving; or portrait
blender -b --factory-startup -P traffic.py                       # Alto, rally van and dog
blender -b --factory-startup -P driver.py                        # the auto driver, awake
```

**The auto ride**, from `blender/ride`:

```bash
blender -b --factory-startup -P look.py -- delhi /tmp/delhi      # quick preview pictures
blender -b --factory-startup -P citybake.py -- delhi             # bake one city
blender -b --factory-startup -P models.py -- auto                # or moving, or tunnel
```

Add `--fast` to `bake.py`, `citybake.py` or `models.py` for a rough trial. These write into `web/public`, so run a full bake before you commit.

**The characters**, from `web`:

```bash
node scripts/shrink-models.mjs           # all of them, or name some: rahul mamata
```

This packs `model-originals/*.glb` into full-size and phone-size copies. The original Blender files for the characters are not in this repo.

**The postcards** start as Blender scenes and drawn flowers. A Python script then repaints them stroke by stroke, and Chrome saves the result. From `art/postcards`, on a Mac with Blender and Chrome installed:

```bash
python3 draw.py                          # all of them, or name some: srinagar/1947 delhi/corner
```

The scenes are in `blender/postcards`, with `scenes.py` for Kashmir, `scenes_delhi.py` for Delhi and `scenes_lucknow.py` for Lucknow, and the brushwork is in `paint.py`. Renders are kept in `art/postcards/render`, which is not in the repo. Delete a scene's files there after you change it.

## Privacy

- **Visitor count:** adds one per browser and remembers that in local storage. The store holds only the total.
- **Debate:** the page tells you whether AI is on. If it is, your messages go through this site's server to Groq. The conversation is kept for up to an hour, and deleted when the debate ends. To enforce the daily limit, the server stores a hash of your network address that changes every day, not the address itself.
- **Local storage:** also holds your time of day, sound settings and the number of AI debates today.
- **YouTube:** its player loads only once you start the radio, turn on the street sound or take the auto ride with songs on.
- **Analytics:** Vercel Web Analytics measures page views.

## Accessibility and fallbacks

- Everything you can tap in the scene is also a labelled button that works with a keyboard and a screen reader.
- With reduced motion turned on in your system settings, the moving street and interface animations are stilled or cut down.
- If a detailed model does not load, a simple one takes its place. If a city does not load, the ride goes on without it.
- Without WebGL 2, the site shows a message that explains the problem.

## The story so far

The first version went up on 19 December 2026, with boxes and spheres for people.

| Then: 19 December | Now |
|---|---|
| <img src="docs/screenshots/desktop-1920x1080.png" alt="The first prototype, with simple shapes for the characters"> | <img src="docs/readme/tapri-night.jpg" alt="The tapri today"> |

| Date | What was added |
|---|---|
| 19 Dec | Greybox tapri, the radio display, the first Modi model and his pour |
| 22 Dec | The full seated cast, the realistic street, rain and winter scenes, street sound, the radio playlist, tapri talk and the Alto |
| 23 Dec | Newspaper, dog, rally van, loading screen, launch on Vercel, and the auto ride with all seven cities |
| 24 Dec | Debate with the vegetable seller, voices, and the auto ride on phones |

The early layout plan is in [`docs/phase1-scene-composition.md`](docs/phase1-scene-composition.md).

## Contributing

Bug reports and ideas are welcome in [Issues](https://github.com/architjagadeb/ChaiPeCharcha/issues). For a bug, please include your device, browser and a screenshot.

If you suggest a joke, aim it at politics and power. Real quotes, factual claims about real people, and jokes about religion, caste or community do not belong here.

## Credits and licence

Made with ❤️ by [Archit](https://architjagadeb.vercel.app/).

Songs play through YouTube and belong to their owners. No music files are stored in this repo.

Other people's work is listed in [CREDITS.md](CREDITS.md).

There is no open-source licence yet. You are welcome to read the code and learn from it, but please ask before you reuse the code, models or artwork.
