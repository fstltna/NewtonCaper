# NewtonCaper

Version 0.5.2, for testing. See [CHANGELOG.md](CHANGELOG.md) for what changed in each version.

A mystery for the MessagePad 2000/2100 (Newton OS 2.1). The Storm Pearl has vanished aboard the airship *Halcyon*. Find out who took it, what it is hidden in and where that is stashed, before two to four rival detectives do.

It is a game of questions, cards and deduction in the family of the classic whodunit board games. The story, people, things, deck plan, pictures and sounds are its own.

![Moving, asking and the end of a game, from the test simulator](screenshots.png)

## Rules

There are 22 cards: 7 people, 7 things and 8 places. One of each kind is the answer. The others are dealt to the detectives.

- Roll, then tap a marked square or place. A lift joins the bridge and the engines, and works with any roll.
- On entering a place, ask about it together with a person and a thing of your choice.
- The others answer in turn. The first who holds any of the three cards has to show one, and only the detective who asked sees which.
- You cannot ask in the same place twice running.
- On your turn you can charge: name all three. If you are wrong, you lose. A rival who is wrong only answers from then on.

| People | Things | Places |
|---|---|---|
| Bram, the stoker | Cello | Bridge |
| Odile, the singer | Teapot | Archive |
| Fitch, the juggler | Hatbox | Aviary |
| Ingrid, the botanist | Birdcage | Theater |
| Tobias, the clockmaker | Globe | Engines |
| Zuri, the mapmaker | Loaf | Mailroom |
| Pascal, the baker | Umbrella | Sail loft |
| | | Baths |

## Playing

You are the star. **New** picks the level and the number of rivals. When a rival asks and you hold several of the cards, tap the one to show. Tap the deck to hurry the rivals.

**Notes** opens the notebook. Tap a box for a cross (no), a dot (yes) or a question mark. Your own cards, the cards you are shown and everybody who had nothing to show are marked for you; the last can be switched off in Prefs. The same window is used to pick the cards for a question or a charge. **Log** lists all the questions.

The game in progress and the results are kept. The **i** button has Help, About and Prefs.

The rivals know only what a player in their seat would. Easy ones often don't listen, and may guess. Medium ones miss about half of what others say. Hard ones hear everything, count hands and remember every card that was shown.

There is no game for several people on one Newton.

## Installing

Install `NewtonCaper.pkg` (about 109 KB) like any other package. It works with the screen upright or sideways.

## Files

`NewtonCaper.pkg` is the package. `NewtonCaper.ns` and `NewtonCaper.f` (Mac line ends, for NTK) are joined from `src/` by `python3 pkg/join.py`: change things in `src/`. `tools/` makes the pictures, the sounds and the icon. `tests/` has a simulated Newton.

## Building with NTK 1.6.4

1. **File > New Project**, then **Project > Settings**: Application Name `NewtonCaper`, Application Symbol `NewtonCaper:fstltna`, Platform `Newton 2.1`.
2. Add `NewtonCaper.f` to the project.
3. **File > New Layout**, draw one plain **clView**, save it as `NewtonCaper.lyt`, add it and mark it as the main layout. Keep `NewtonCaper.f` above it.
4. Give the clView an **afterScript** slot:

   ```
   foreach slot, val in kNcBase do thisView.(slot) := val;
   ```

5. For the icon, copy `icon/NewtonCaper Icons` with its `.rsrc` and `.finf` entries into the BasiliskII shared folder and add it to the project.
6. **Project > Build Package**.

## Building without NTK

Build [tntk](https://github.com/ekoeppen/tntk) with `pkg/newt0-fixes.patch` applied, as in NewtonGo's README, then:

    python3 pkg/build.py ../tntk/build/tntk ../tntk/examples/native

## What's been tested

`python3 tests/test_game.py` plays whole games with the pen in a simulated Newton. It checks the moves against a second copy of the deck, that whatever a rival concludes is true and never uses cards it hasn't seen, and that a game survives closing at every stage. With `-p` it tests the compiled package.

A whole game has been played in Einstein, and it works there upright and sideways.

**Not tested yet:** a real Newton, and building in NTK. Please look out for:

- whether the names on the deck and in the notebook are centered and fit in the Newton's own font
- whether the notebook fits the screen, upright and sideways, and its boxes are easy to hit
- whether the rivals' turns go by at a good speed
- turning the screen, and switching the Newton off, in the middle of a game

## License

GPL v3, see `LICENSE`. (C) 2026 Marisa Giancarla
