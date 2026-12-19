# Phase 1: scene composition proposal

Status: approved and implemented on 2026-12-19, with Nirmala Sitharaman moved to the middle of the ruling bench. The radio dialogue display replaced the speech bubbles, also on 2026-12-19. Units are metres. Y is up, the customer looks toward -Z, x is negative on screen left.

## Camera

| | Desktop (landscape) | Phone (portrait) |
|---|---|---|
| Position (x, y, z) | 0, 1.75, 4.8 | 0, 3.2, 5.2 |
| Looks at | 0, 1.05, -0.3 | 0, 0.8, -0.2 |
| Vertical FOV | 40 (wider below 16:10) | about 54, held to a constant width |
| Feel | Standing customer, just above seated eye level | Higher, looking down, so the rows stack vertically |

Slight pointer/touch parallax only. No orbit or zoom.

## Desktop layout (top view)

```
                 [ stall back wall, shelves, signboard ]
                              ( MODI )
                        [===== COUNTER =====]
          (Ravi Kishan)                       (Akhilesh)
       (Nirmala)                                 (Mamata)
    (Nitin Gadkari)                                 (Rahul)
        \ bench: ruling                  bench: opposition /

                          [ customer / camera ]
```

The benches form a V that opens toward the customer.

## Seats (head centre height in brackets)

| Character | Desktop x, z | Phone x, z (head y) |
|---|---|---|
| Modi, behind counter (y 1.78; phone 2.05) | 0, -1.5 | 0, -1.9 |
| Nitin Gadkari, left front | -1.85, 0.95 | -0.50, 1.55 (0.98) |
| Nirmala Sitharaman, left middle | -1.68, 0.0 | -0.86, 0.15 (1.18) |
| Ravi Kishan, left back | -1.35, -0.95 | -0.72, -1.15 (1.45) |
| Rahul Gandhi, right front | 1.85, 0.95 | 0.50, 1.55 (0.98) |
| Mamata Banerjee, right middle | 1.68, 0.0 | 0.86, 0.15 (1.18) |
| Akhilesh Yadav, right back | 1.35, -0.95 | 0.72, -1.15 (1.45) |

Desktop seated head y is 1.28.

A projection check at 1920x1080, 1440x900, 1280x960, 430x932, 390x844 and 360x640 puts all seven heads fully on screen, with at most a few pixels of head-edge overlap. Smallest head: about 106 px on desktop, 50 px on the smallest phone (above the 44 px tap target).

## Phone layout

A separate arrangement, not a scaled desktop: Modi at the top, then three staggered rows of two. Raised back seats and a high camera separate the rows. The chai table sits between the rows and the radio display takes the bottom edge. The signboard shrinks and side props move inward or drop out.

## Radio dialogue display

No text floats over any character. A radio-styled HTML panel (wooden casing, brass trim, amber dial) sits at bottom centre. The small shelf radio stays where it was, and its dial lamp pulses while someone speaks (steady with reduced motion).

| Screen | Panel size (px) |
|---|---|
| Desktop and tablet | 420 x 104 |
| Phone 390x844, 430x932 | up to 366 x 92 |
| Short portrait (up to 700 px tall) | up to 366 x 76, no speaker grilles |
| Phone landscape | 330 x 70, no speaker grilles |

- Music (default): track name, artist, previous, play/pause, next. Placeholder tracks; audio is disabled, so the controls change the display only. The artist line holds the tap hint until the first tap.
- Dialogue: speaker name and line replace the music view. Lines are limited to 70 characters (longer ones are cut with an ellipsis).
- A line stays 3 to 6 s depending on length, then the music view returns with the same track and play state. With audio later, it should end with the clip.
- A new tap interrupts at once and restarts the timer and reaction. Tapping empty space ends the line early.
- Modi's pour uses the same display. If interrupted, the kettle returns to the stove.
- Screen readers hear new dialogue, not track changes. Tab reaches the seven characters, then the radio controls.

The customer's chai table moved from z 2.3 to 0.95 (desktop) and from 2.75 to 0.8 (portrait, a little narrower), so the panel does not cover it. In portrait the parody label is at the top of the screen.

## Silhouettes

About 2.5 heads tall seated; head diameter about 0.58 m (phone 0.52).

| Character | Placeholder cues |
|---|---|
| Modi | white hair and full beard, rimless glasses, half-jacket |
| Nirmala Sitharaman | short grey hair, glasses, sari drape |
| Nitin Gadkari | broad round face, thin grey hair, glasses, stout kurta |
| Ravi Kishan | black swept-back hair, moustache, bright kurta |
| Rahul Gandhi | dark hair, stubble, white T-shirt |
| Mamata Banerjee | tied-back hair, white sari with blue border |
| Akhilesh Yadav | red cap, white kurta, dark half-jacket |

## Lighting and props

- Night sky gradient, light fog.
- Warm bulb over the counter (key), with a soft shadow.
- Cool blue fill from the street (rim).
- Small orange glow from the stove.
- Props: stall roof, "Chai Pe Charcha" signboard, kettle on stove with steam, glass jars, kulhads, radio (decorative), street lamp, wall posters with original placeholder art.
- A visible "Parody" label.

## Interaction and motion

- Idle: breathing, slight head movement, offset per character; kettle steam; bulb flicker.
- Click or tap: head and torso turn to the customer, a small hop or nod, a placeholder line on the radio display, back to idle when the line ends. One active at a time.
- Modi also pours a glass: "Friends, ye lo aapki chai".
- Keyboard: Tab between characters, Enter to talk. Reduced-motion setting respected.
- No audio.

## Implementation

Vite, React, TypeScript, three, @react-three/fiber. The radio display is plain HTML over the canvas, so no extra dependency. All code in `web/` (currently empty). Character and layout data in one config file, so GLB models can later replace placeholders one by one. Loading screen, error boundary and a no-WebGL message.
