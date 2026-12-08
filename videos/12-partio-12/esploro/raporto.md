# Game 12 — Gukesh D – Javokhir Sindarov, 0–1 (research report)

Compiled 8 Dec 2026, ≈18:00–18:40 UTC, about 1 hour after the game ended (≈17:20 UTC). At
that time the following were **not yet published**:

- the full Chess.com report (only a flash stub);
- the FIDE game-12 report;
- a ChessBase report (only the live page);
- the Lichess blog round-12 post;
- full press-conference coverage.

The only press-conference quote available is Gukesh's, via TWIC. See "Open questions" for the
pages to recheck.

**Evaluation conventions:**

- All engine scores are **from White's point of view** (negative = Black better).
- "Sesse" is the analysis.sesse.net history archive (Stockfish dev, 64 cores).
- "Cloud" is the Lichess cloud eval.
- Both were fetched for every ply; the raw dump is in the scratchpad, not in the repo.
- Sesse mate scores carry no sign; the PVs show Black is the side mating.

---

## Basics

| | |
|---|---|
| Event | FIDE World Championship Match 2026 ("Salesforce FIDE World Championship Match 2026"), game 12 of max. 14 |
| Date / place | Tuesday 8 Dec 2026, Geneva, Switzerland. Round start 15:00 CET (14:00 UTC) [FIDE-regs 4.6.1; L-tour; CC-flash] |
| White | **Gukesh D** (IND, defending champion, 2710) [L-pgn; TWIC] |
| Black | **Javokhir Sindarov** (UZB, challenger, 2782) [L-pgn; TWIC] |
| Result | **0–1**, Sindarov won with Black. Last move 33...Qe2+, after which Gukesh resigned (66 plies; TWIC PGN `PlyCount "66"`). Confirmed by the Lichess PGN, TWIC PGN, Sesse and every report below. |
| Opening | **Petrov (Petroff/Russian) Defence, Nimzowitsch Attack (5.Nc3), ECO C42** [L-pgn; TWIC "C42 Petrov"; ANI names the same variation, citing FIDE's post] |
| First moves | 1.e4 e5 2.Nf3 Nf6 3.Nxe5 d6 4.Nf3 Nxe4 5.Nc3 Nxc3 6.dxc3 Nc6 7.Be3 Bf5 8.Qd5 Qd7 9.O-O-O Be7 10.h4 a6 11.Kb1 h6 12.Re1 Be6 |
| Duration | ≈ 3 h 21 min of clock time used (White 112:15 + Black 88:36), so the game ended ≈ 18:20 CET. This is my estimate from the Lichess clocks. |
| Match score after game 12 | **Sindarov 7 – Gukesh 5** [CC-flash; TWIC crosstable; UzDaily-1; zamin.uz] |
| Remaining | 2 classical games. Wed 9 Dec is a free day. **Game 13 is Thu 10 Dec, 15:00 CET, Sindarov White.** **Game 14 is Fri 11 Dec, 15:00 CET, Gukesh White.** A tie-break, if needed, would be Sat 12 Dec. [FIDE-regs 4.6.1; colours from FIDE-regs 4.9: "The player who gets white in the first game shall have white in all odd standard games" (Sindarov had White in game 1); CC-flash; zamin.uz] |
| What decides it | "The player who scores 7.5 points or more wins the World Championship Match. No further games shall be played." [FIDE-regs 4.4.1]. Sindarov needs **½ point, i.e. a draw in either game** [CC-flash; TWIC; ChessBase-live]. Gukesh must **win both** to reach 7–7 [ANI]. |
| Tie-break (if 7–7) | Per FIDE-regs 4.4.2: **4 rapid games at 15 min + 10 s**. If still level, 2 games at 10+5. Then 2 games at 3+2. Then single 3+2 games, colours reversed each time, until one is decisive. 10-minute pause between games. |
| Draw rule | "The players cannot draw a game by agreement before black's 40th move" [FIDE-regs 4.3]. This matters for Gukesh's "take the draw" quote below. |
| Prize money | US$2.5 M fund. "two hundred thousand (200,000) USD for each game won"; the remaining balance is split equally. If the match is decided on tie-break, the split is 1.3 M / 1.2 M. [FIDE-regs 4.5] |

**Match so far** (results and openings from the Lichess broadcast headers [L-tour]; move counts
and dates from the TWIC crosstable):

| G | Date | White | Black | Result | Moves | Opening | Score S–G |
|---|---|---|---|---|---|---|---|
| 1 | 24 Nov | Sindarov | Gukesh | ½ | 38 | Ruy Lopez, Berlin | ½–½ |
| 2 | 25 Nov | Gukesh | Sindarov | ½ | 20 | London System | 1–1 |
| 3 | 26 Nov | Sindarov | Gukesh | ½ | 60 | Ruy Lopez, Berlin | 1½–1½ |
| 4 | 28 Nov | Gukesh | Sindarov | ½ | 34 | Petrov, 3.d4 | 2–2 |
| 5 | 29 Nov | Sindarov | Gukesh | 1–0 | 47 | Réti / KIA | 3–2 |
| 6 | 30 Nov | Gukesh | Sindarov | 0–1 | 25 | Sicilian, Hyperaccelerated Dragon | 4–2 |
| 7 | 2 Dec | Sindarov | Gukesh | ½ | 48 | French, Exchange | 4½–2½ |
| 8 | 3 Dec | Gukesh | Sindarov | ½ | 41 | English | 5–3 |
| 9 | 4 Dec | Sindarov | Gukesh | ½ | 41 | Modern | 5½–3½ |
| 10 | 6 Dec | Gukesh | Sindarov | ½ | 43 | Petrov, 5.Nc3 | 6–4 |
| 11 | 7 Dec | Sindarov | Gukesh | 0–1 | 68 | Réti / KIA | 6–5 |
| 12 | 8 Dec | Gukesh | Sindarov | 0–1 | 33 | Petrov, 5.Nc3 | **7–5** |

- **Relation to game 10.** Game 12 repeats the game-10 line (5.Nc3 Nxc3 6.dxc3). In game 10
  Sindarov went 6...Be7 7.Be3 Nc6 8.Qe2. Here he played **6...Nc6 7.Be3 Bf5**, so the games diverge
  at move 6. They don't transpose, because 7...Bf5 replaces 7...Be7. [L-pgn of games 10 and 12]
- **PGN with clocks** is saved to `videos/12-partio-12/partio-12.pgn`.
  - Source: https://lichess.org/api/broadcast/round/vRbnvNEi.pgn
  - The broadcast's `Date`/`UTCDate` header said "2026.11.11" (wrong). I corrected `Date` to
    2026.12.08 and dropped `UTCDate`/`UTCTime`, with a comment in the file.
  - The move text is untouched. It is identical to TWIC's `wch26_12.pgn` (which has no clocks).
  - It parses with python-chess (66 plies), and the final FEN matches Sesse's.

---

## Moves & key moments (with move numbers)

Full score:
1.e4 e5 2.Nf3 Nf6 3.Nxe5 d6 4.Nf3 Nxe4 5.Nc3 Nxc3 6.dxc3 Nc6 7.Be3 Bf5 8.Qd5 Qd7 9.O-O-O Be7
10.h4 a6 11.Kb1 h6 12.Re1 Be6 13.Qd2 O-O-O 14.Nd4 Nxd4 15.Bxd4 Rhg8 16.c4 h5 17.b3 g6 18.f3 Rde8
19.Qf2 Kb8 20.Be2 Qd8 21.g4 Bf6 22.Bd3 Bd7 23.Reg1 Bc6 24.Rh3 Qe7 25.Kc1 Qe6 26.Kd2 Be5 27.c3 Bf4+
28.Kc2 Re7 29.Rhh1 Rge8 30.gxh5 gxh5 31.Rg7 Bd7 32.Qg2 c5 33.Bf2 Qe2+ 0–1

### TWIC annotations (Mark Crowther, annotated PGN `wch26_12.pgn`), verbatim

| Move | Symbol | Comment |
|---|---|---|
| 8.Qd5 | N ($146) | *(no comment)* |
| 9.O-O-O | | alternative: 9.Qb3 |
| 12.Re1 | = ($11) | alternative: 12.Nd4 Nxd4 13.Rxd4 |
| 18.f3 | | "Black is absolutely fine." |
| 22...Bd7 | | "This position should most likely end in a draw but now Gukesh chooses completely the wrong plan." |
| 23.Reg1 | ?! | |
| 25.Kc1 | ?! (the article text says "25.Kc1?") | alternative: 25.g5 Bxd4 26.Qxd4 |
| 26.Kd2 | ? | "A losing move and idea." |
| 26...Be5 | ! | |
| 27.c3 | | "Already Gukesh knew he was losing." |
| 31.Rg7 | ?! | "This makes things worse." Alternative: 31.Kb2 "trying to hang tough may have been better." |
| 31...Bd7 | ! | "Evaluation -5." |
| 33...Qe2+ | ! | "A nice finish from Sindarov." Line: 34.Bxe2 Rxe2+ 35.Kd1 Rd2+ 36.Kc1 Ree2 |

TWIC article text: "between 23.Reg1?!, 25.Kc1? and 26.Kd2? he went from equal to lost in just four
moves."

### Engine evaluation after each move (moves 18–33)

Sesse (depth in brackets) and Lichess cloud. The plies marked "soft" had Sesse depth of only 16–20.

| Move | Sesse | Cloud | Note |
|---|---|---|---|
| 18...Rde8 | 0.00 (54) | 0.00 | dead equal |
| 20...Qd8 | 0.00 (79) | 0.00 | |
| 22.Bd3 / 22...Bd7 | 0.00 | 0.00 | |
| 23.Reg1 | 0.00 (66) | 0.00 | TWIC ?!, engines unbothered |
| 24.Rh3 | 0.00 (68) | 0.00 | |
| 25.Kc1 | 0.00 (49) | −0.40 | Sesse still 0.00 |
| 25...Qe6 | −0.06 (57) | −0.12 | Sesse best: **26.Kb1** (king back) |
| **26.Kd2?** | **−4.16** (49) | **−3.63** | **the turning point by the engines** |
| 26...Be5 | −4.91 | −4.49 | |
| 27.c3 | −5.96 | −4.14 | engine best for Black: 27...hxg4 28.fxg4 f5 |
| 27...Bf4+ | −3.26 (20, soft) | −2.56 | less precise than ...hxg4, still winning |
| 28.Kc2 | −3.17 (20, soft) | −2.77 | |
| 29...Rge8 | −4.02 | −2.92 | |
| 30.gxh5 / 30...gxh5 | −4.32 / −3.35 (both soft) | −2.25 / −2.94 | |
| **31.Rg7?!** | **−6.74** (51) | −5.65 | |
| 31...Bd7! | −6.92 | −6.02 | |
| **32.Qg2** | **−9.40** | −7.82 | |
| 32...c5 | (n/a) | −8.47 | |
| **33.Bf2** | **−23.34** (53) | −11.53 | allows the queen sacrifice |
| **33...Qe2+!** | forced mate for Black, "m 28" (93) | −11.85 | Gukesh resigned |

(Plies 12–35 are not in the Sesse archive; the cloud shows 0.00 to +0.24 for that stretch.)

### Key moments

1. **6...Nc6 and 7...Bf5: Sindarov's opening choice.**
   - 7...Bf5 is rare. In the Lichess masters DB the position after 7.Be3 has 131 games: 7...Be7 107,
     7...Bf5 11.
   - ANI/Tribune: "Sindarov playing 7. Bf5, a rare move, with only eight games in this position"
     (their DB is unnamed).
     ANI misnumbers it as "7. Bf5".
   - He played 7...Bf5 in 10 s and 6...Nc6 in 11 s [L-pgn clocks], so it was clearly prepared.

   *Claimed by: ANI (fact); Lichess masters DB (my query).*
2. **8.Qd5: novelty.**
   - TWIC marks it N ($146).
   - ANI: "Gukesh replied with Qd5, playing a new move in the position".
   - The Lichess masters DB has **0 games** with 8.Qd5 after 7...Bf5. Known moves: 8.Qd2 7, 8.Bb5 2,
     8.Bd3 1, 8.h3 1. TWIC gives Predke–Xu Xiangyu, Moscow 2019 (8.Qd2, ½) as a reference game.
   - Gukesh spent 4:21 on 8.Qd5.

   *Claimed by: TWIC, ANI; consistent with the Lichess masters DB.*
3. **Long early thinks.** 10...a6 cost Sindarov 11:39. **11.Kb1 cost Gukesh 20:05**, the longest
   think of the game [L-pgn clocks]. PTI live update: Gukesh was "spending 14 minutes and 59 seconds on the
   decision — the longest think of Game 12 so far". That is a live snapshot taken mid-think, so the
   numbers differ.
4. **12.Re1.**
   - ANI/Tribune's own wording: "on move 12 he played Re1, although it diverted his rook from the
     action on the d-file". The News Mill's rewrite of the same ANI copy attributes this to the
     commentators ("which commentators noted…"); the Tribune text does not.
   - TWIC gives "=" and suggests 12.Nd4.
   - The engines stay at ≈0.00, so this is a plan criticism, not an eval drop.

   *Claimed by: commentators (via ANI, paraphrase); TWIC.*
5. **Moves 13–25: "sterile-looking middlegame"** (Chess.com flash report).
   - Both sides castled queenside (9.O-O-O, 13...O-O-O).
   - TWIC after 18.f3: "Black is absolutely fine."
   - Sesse shows 0.00 from move 18 to 25.
   - PTI's live predictor at move 19: draw 81 %, Gukesh 8 %, Sindarov 11 %.
6. **Gukesh plays for a win: 21.g4, 23.Reg1, 24.Rh3.** Gukesh himself: "I was trying to get some g4
   stuff, but he's supersolid" (TWIC, press conference). TWIC after 22...Bd7: "now Gukesh chooses
   completely the wrong plan."
7. **The king walk 25.Kc1 and 26.Kd2: the turning point.**
   - **Engines:** 25.Kc1 is still 0.00 (cloud −0.40). **26.Kd2 drops to −4.16 (Sesse) / −3.63
     (cloud)**. Sesse wanted 26.Kb1, returning the king. After 26.Kd2 the engine line is 26...Be5
     (played), then ...hxg4, fxg4 and ...f5, opening files against White's king in the centre.
   - **TWIC:** 26.Kd2? "A losing move and idea."; 26...Be5!; after 27.c3: "Already Gukesh knew he was
     losing."
   - **Commentators:** Svidler and Leko called 25.Kc1 and 26.Kd2 positional errors that led to a
     losing position, and said Gukesh was "going in the wrong direction" [ANI / The News Mill;
     paraphrase].
   - **Sindarov, per UzDaily (paraphrase):** Gukesh's plans, including the rook move to h3, were
     mistakes in an equal position, and he misjudged the king manoeuvre to d2.
   - **Chess.com flash:** "In a sterile-looking middlegame, Gukesh ran into trouble after bringing his
     king into the center of the board, and a queen sacrifice on move 33 ended the game on the spot."
   - **PTI:** after move 27, the predictor showed Sindarov 74 %, draw 22 %, Gukesh 4 %.
8. **27...Bf4+: a small slip by Sindarov (engine view only).** Sesse goes from −5.96 to −3.26 and the
   cloud from −4.14 to −2.56. Black's best was 27...hxg4. The position stayed clearly winning. Sesse
   depth here is only 20. No human source mentions this.
9. **31.Rg7?! Bd7!**
   - White's rook entered g7 (−3.35 → −6.74). TWIC: "This makes things worse."; 31.Kb2 "may have been
     better".
   - Sindarov thought **9:49** and found 31...Bd7! (TWIC: "Evaluation -5."; ANI also highlights
     ...Bd7).
   - Then 32.Qg2 (5:50 think, leaving Gukesh **7:55**) went to −9.40.
10. **33.Bf2 Qe2+!: queen sacrifice and finish.** Gukesh played 33.Bf2 in 10 s with 7:45 left.
    Sindarov thought 4:44 and played 33...Qe2+. White has only two legal replies:
    - 34.Bxe2 Rxe2+ 35.Kd1 Rd2+ 36.Kc1 Ree2. TWIC gives the same line. The rooks crash in, and
      Sesse's main line also wins White's queen on g2 and ends in mate.
    - 34.Kb1 Qxd3+ 35.Kb2 Re2+ 36.Ka3 Qxc3 37.Bxc5 Qa5#. That is mate in 4 per Sesse's refutation
      line.

    Gukesh resigned at once. The lines beyond TWIC's are **engine-derived (Sesse)**. Other sources:
    - TWIC: "A nice finish from Sindarov."
    - ANI: "Sindarov finished the game with a brilliant queen sacrifice with 33…Qe2+".
    - Chess.com headline: "Sindarov Wins With Queen Sacrifice On 21st Birthday".

---

## Clock/time trouble

The time control is 120 min for 40 moves, then 30 min, with +30 s per move **only from move 41**
[FIDE-regs 4.2.2]. So there was no increment at any point in this 33-move game.

Clock after each listed move (Lichess broadcast `%clk`):

| After move | Gukesh (W) | Sindarov (B) |
|---|---|---|
| 10 | 1:50:56 | 1:41:21 |
| 11 | 1:30:51 (11.Kb1 = 20:05) | 1:36:46 |
| 17 | 1:04:50 (17.b3 = 10:51) | 1:27:03 |
| 21 | 0:43:40 (21.g4 = 8:23) | 1:14:06 |
| 22 | 0:35:40 (22.Bd3 = 8:00) | 1:09:01 |
| 25 | 0:31:27 | 0:59:31 |
| 26 | 0:24:33 (26.Kd2 = 6:54) | 0:57:47 |
| 29 | 0:16:59 | 0:46:59 |
| 31 | 0:13:45 | 0:36:52 (31...Bd7 = 9:49) |
| 32 | **0:07:55** (32.Qg2 = 5:50) | 0:36:08 |
| 33 | **0:07:45** (33.Bf2 = 0:10) | 0:31:24 |

- **The deficit.** Gukesh was behind on the clock **from move 11 onward**. He was ~33 min behind by
  move 22 (35:40 vs 69:01), and from move 27 on he had under 25 min.
- **At the end** he had **7:45 for 7 more moves** to reach move 40. Sindarov had 31:24.
- **Framing caution.** ANI says Gukesh's position "crumbled under time pressure". But the engine
  turning point, 26.Kd2, came after a 6:54 think with ~31 min on his clock, not in a time scramble.
  The real time squeeze was moves 31–33, when the position was already lost (−3 to −7). Gukesh
  himself blamed a lost "sense of danger", not the clock (TWIC).
- **Longest thinks.** Gukesh: 11.Kb1 20:05, 17.b3 10:51, 14.Nd4 8:56, 21.g4 8:23, 22.Bd3 8:00.
  Sindarov: 10...a6 11:39, 31...Bd7 9:49, 19...Kb8 6:38.
- **PTI cross-check.** PTI (after 27 moves): "Gukesh has 22:14 on his clock, while Sindarov has 55:58". This agrees with
  Lichess. Sindarov was mid-think on 27...Bf4+ at that moment.

---

## Quotes (players)

**Gukesh, post-game press conference, 8 Dec 2026, as quoted by Mark Crowther (TWIC), verbatim
including TWIC's typo "derserve":**
> "I completely lost a sense of danger. I was trying to get some g4 stuff, but he's supersolid, I
> should just take the draw and go home. If I play like this I guess I derserve it."

https://theweekinchess.com/twic-news-feed/gukesh-blows-up-in-game-12-and-now-sindarov-is-on-the-verge-of-becoming-world-champion

- Single written source so far. The "take the draw" can't mean an offered draw: agreed draws were
  forbidden before Black's 40th move [FIDE-regs 4.3]. He presumably means playing safe/drawish
  moves. TWIC's transcription may be condensed; check it against the press-conference video.

**Sindarov:** "Today was the best day of my life."
- Source: UzDaily.uz (Akbarjon Abrorjonov, 8 Dec 2026, 22:45 Tashkent time), "in an interview after
  the game".
  https://www.uzdaily.uz/en/sindarov-calls-birthday-win-over-gukesh-best-day-of-his-life/
- The interviewer/outlet is **not named**, and the English may be a translation.
- **Single source.** The wording is confirmed in UzDaily's raw page text, but searches in Russian and
  Uzbek found no original-language version.

**The same UzDaily article, reported speech (UzDaily's own sentences, checked in the raw page text;
not Sindarov's direct words):**
- "He said he had been deeply upset by the previous day's defeat and had not even wanted to
  celebrate his birthday the following day."
- "At one point, Sindarov said, he concluded that Gukesh was choosing the wrong plans, including the
  rook move to h3. The position was completely equal, but his opponent was trying to play for a win."
- "He said he had made the same mistake the previous day by trying to win from an equal position and
  losing. In his view, Gukesh underestimated the ideas involving the bishop moves to b5 and b4, after
  which Black's position became completely winning." (See Open question 5.)
- "Commenting on the king manoeuvre to d2, Sindarov said Gukesh did not fully believe that Black had
  a way to continue fighting because his own bishop was very strong."
- Roman Vidonyak (his coach) "asked whether Sindarov would have been happy if someone had offered him
  a one-point lead after 11 rounds at the start of the tournament." Sindarov said he certainly would
  have been, and that the talk helped him recover.
- "Gukesh was also playing well and had demonstrated an incredible, fantastic level in the recent
  games."

**Do NOT use as game-12 quotes:**
- The Deccan Chronicle/PTI article reprints **game-11** press-conference lines:
  - Gukesh: "I am happy to finally break him. Three more games, still a lot of work to do", "I
    think it is most satisfying to just be alive in the match", "Losing two games in a row was quite
    painful".
  - Sindarov: "Probably I needed to play by position, not by time…".
- zamin.uz article 229223 (Sindarov on a queen sacrifice, "billions of variations", Vidonyak) is
  about **game 10**.
- A Gukesh line "I should have just sensed the danger earlier" is from **game 6**. It is similar
  wording, so don't mix the two up. It comes from a search snippet of an Al Jazeera game-6 report;
  the page itself was not fetched.

## Quotes (commentators)

- **Mark Crowther (TWIC)**, report of 8 Dec:
  - "The Petroff led to a solid position for Black and equality."
  - "between 23.Reg1?!, 25.Kc1? and 26.Kd2? he went from equal to lost in just four moves."
  - "Javokhir Sindarov, on his 21st birthday, made no mistake in taking his chance, finishing things
    with a Queen sacrifice on move 33."
  - "this was a sad end to the match. There are still two games to go, but there really is no coming
    back from this. The sudden complete collapse by Gukesh was shocking."
  - Annotations as quoted in the TWIC table above.
- **Peter Leko** (GM, official FIDE broadcast): Gukesh would need "the biggest miracle" to stop
  Sindarov. Exact ANI sentence: "Sindarov has virtually won the 14-game match, unless Gukesh can make
  'the biggest miracle', as described by GM Peter Leko on FIDE commentary, to deny the Uzbek GM the
  title." Only "the biggest miracle" is Leko's; "virtually won" is ANI's own wording.
  https://www.tribuneindia.com/news/chess-errors/world-chess-championship-sindarov-wins-game-12-in-style-with-queen-sacrifice-gukesh-in-must-win-situation-for-remaining-two-games
- **Peter Svidler and Peter Leko** (FIDE broadcast): 25.Kc1 and 26.Kd2 were positional errors, and
  Gukesh was "going in the wrong direction". This is a **paraphrase via ANI**; don't put quote marks
  on it in the video unless a primary source turns up.
- **12.Re1 and the d-file:** this is ANI's own remark in the Tribune text. Only The News Mill's
  rewrite credits it to "commentators", so don't attribute it to Svidler/Leko.
- **FIDE social post** (via ANI): "SINDAROV BOUNCES BACK!"
- **Chess.com flash report** (NM Anthony Levin, a writer): "In a sterile-looking middlegame, Gukesh
  ran into trouble after bringing his king into the center of the board, and a queen sacrifice on
  move 33 ended the game on the spot." Also: "A single draw in the remaining two games is enough for
  Sindarov to become the 19th undisputed world champion." Chess.com blocks curl, so these were
  checked via a verbatim-extraction fetch, not raw HTML.
  https://www.chess.com/news/view/2026-fide-world-chess-championship-game-12
- **Not found yet:** Chess.com's broadcast was hosted by Judit Polgár and Arturs Neiksans, and
  GM Rafael Leitão is to annotate [CC-flash]. **No verbatim lines from Polgár, Giri or other
  Chess.com/ChessBase commentators were found.**
- **Video:** the FIDE official commentary stream for game 12 (title "♟ Chess | Salesforce FIDE World
  Championship 2026 | Game 12 | Gukesh D 🆚 Javokhir Sindarov") is https://www.youtube.com/watch?v=NcHVyO4Eg-Q,
  embedded by TWIC. The no-commentary feed is https://www.youtube.com/watch?v=UFQuL70rNwg. I did not
  watch either; the press conference is probably at the end of the commentary stream.

---

## Context & stats

- **Birthday:** Sindarov turned **21 on 8 Dec 2026**, the day of the game. Sources:
  - Chess.com flash: "Sindarov Wins With Queen Sacrifice On 21st Birthday".
  - TWIC: "on his 21st birthday".
  - ChessBase live page: "won game twelve on Tuesday, on his 21st birthday".
  - zamin.uz; UzDaily.

  So he was born 8 Dec 2005; Wikipedia was not checked.
- **Bounce-back:** he lost game 11 the day before (his first loss of the match) and won the very next
  game. FIDE's post: "SINDAROV BOUNCES BACK!" (via ANI).
- **Two-point lead restored:** 7–5. The lead was 2 points after every game from 6 to 10, cut to 1 by
  game 11, and is back to 2 (Lichess/TWIC results).
- **Match tally after 12 games** (Lichess/TWIC): Sindarov 3 wins (games 5, 6, 12), Gukesh 1 win
  (game 11), 8 draws. Sindarov has won **twice with Black** (games 6 and 12). Game 12 (33 moves) is
  the second-shortest decisive game after game 6 (25 moves).
- **Petrov:** Sindarov has played the Petrov three times in this match (games 4, 10 and 12). In
  game 6 he answered 1.e4 with the Sicilian (Hyperaccelerated Dragon) and won. Game 12 is the second
  5.Nc3 Petrov, after game 10 (draw). [Lichess headers]
- **Title stakes:** a draw in either remaining game makes Sindarov "the 19th undisputed world
  champion" [CC-flash]. zamin.uz calls it "a historic step" but gives no specific record.
- **Ages:** ChessBase's live-page intro still says "Both players are 20 years old", which is outdated
  as of today.
- **No "first since…" record statistic** was found in reliable sources yet.

---

## Open questions / conflicting info

1. **Full reports not yet out** (checked ≈18:30 UTC 8 Dec).
   - Chess.com: still a flash stub ("Come back later…").
   - FIDE: no game-12 post in the WordPress feed (latest is the game-11 report, posted 22:58 the
     previous night; FIDE reports come ~5 h after the game).
   - ChessBase: https://en.chessbase.com/post/world-championship-2026-12 returned 404.
   - Lichess blog: the Atom feed's newest WCC post is "WCC 2026 Round 11: Gukesh strikes back".

   **Recheck** for Sindarov's press-conference words and commentator quotes:
   - https://www.chess.com/news/view/2026-fide-world-chess-championship-game-12
   - https://www.fide.com/wp-json/wp/v2/posts?per_page=5
   - https://lichess.org/@/Lichess/blog.atom
   - https://en.chessbase.com
2. **7...Bf5 frequency:** ANI says 8 earlier games; the Lichess masters DB says 11. Different
   databases.
3. **ANI's move numbering is wrong**: "7. Bf5" should be 7...Bf5. An earlier summary's "7...Qd5" was
   a summariser artefact; the raw Tribune text just says "Qd5" (= 8.Qd5). Always number from the PGN.
4. **TWIC's symbol for 25.Kc1** is "?" in the article text and "?!" ($6) in the PGN.
5. **UzDaily's "bishop moves to b5 and b4"** really is in UzDaily's text (raw page checked), but no
   bishop went to b5 or b4 in the game. Gukesh's bishops went Be3–d4–f2 and Bf1–e2–d3; Black's went
   Bf5–e6–d7–c6–d7 and Be7–f6–e5–f4. It probably refers to *ideas* in Sindarov's analysis (e.g. a
   Black bishop going to b5 or b4 in a line), or it is a translation slip (perhaps for the pawn moves
   b3/c4). **Do not use** until the original interview is found.
6. **"Best day of my life"** is single-source, with an unnamed interviewer and possible translation.
   Look for the original (FIDE/Chess.com interview video, kun.uz, gazeta.uz).
7. **Gukesh's "I should just take the draw and go home"** is TWIC's transcription only. Agreed draws
   were not allowed before move 40, so it is figurative. Verify the wording in the press-conference
   video.
8. **Time-trouble framing:** "crumbled under time pressure" (ANI) vs the engine turning point at
   26.Kd2 with ~31 min left. Both are true in sequence; see the Clock section.
9. **PTI's move-11 think of "14 minutes and 59 seconds"** is a live snapshot; the final figure from the
   Lichess clocks is 20:05.
10. **The Deccan/PTI article contradicts itself.** It says Sindarov is "three draws away" and that
    Gukesh needs "one more win and two draws" (leftover pre-game text). A search snippet also said
    "remaining three games". Both are wrong after game 12; two games remain.
11. **Sesse coverage gaps:** no Sesse evals for plies 2, 12–35, 41, 44 and 64. Several plies in the
    decisive phase (54, 55, 59, 60) are only depth 16–20.
12. **Lichess PGN date header** said 2026.11.11 (a broadcast metadata error); corrected in the file.

---

## Sources

Primary data
- [L-tour] Lichess broadcast (tour + round list): https://lichess.org/broadcast/fide-world-chess-championship-2026/qfkdt8mn · API https://lichess.org/api/broadcast/qfkdt8mn
- [L-pgn] Game 12 PGN with clocks: https://lichess.org/api/broadcast/round/vRbnvNEi.pgn · game page https://lichess.org/broadcast/fide-world-chess-championship-2026/game-12/vRbnvNEi/AiVxfFne
- Game 10 PGN (opening comparison): https://lichess.org/api/broadcast/round/NhfhTSep.pgn
- [TWIC-pgn] TWIC annotated PGN (Mark Crowther): https://theweekinchess.com/assets/files/pgn/wch26_12.pgn
- [FIDE-regs] Regulations for the FIDE World Championship Match 2026 (arts. 4.2.2, 4.3, 4.4, 4.5, 4.6.1, 4.9): https://doc.fide.com/docs/DOC/2026_2FC_decisions/CM2-2026_06.pdf
- Lichess masters opening explorer: https://explorer.lichess.ovh/masters (queried for the positions after 7.Be3 and 7...Bf5)
- Sesse history archive: https://analysis.sesse.net/history/move<ply>-<FEN>.json, plus the live log `esploro/sesse.json`
- Lichess cloud eval: https://lichess.org/api/cloud-eval
- FIDE commentary stream: https://www.youtube.com/watch?v=NcHVyO4Eg-Q · no-commentary: https://www.youtube.com/watch?v=UFQuL70rNwg

Reports
- [TWIC] Mark Crowther, "Gukesh blows up in game 12 and now Sindarov is on the verge of becoming World Champion", 8 Dec 2026: https://theweekinchess.com/twic-news-feed/gukesh-blows-up-in-game-12-and-now-sindarov-is-on-the-verge-of-becoming-world-champion
- [CC-flash] Chess.com, NM Anthony Levin, "2026 Salesforce FIDE World Championship Game 12: Sindarov Wins With Queen Sacrifice On 21st Birthday, Needs Draw To Win Match" (flash version): https://www.chess.com/news/view/2026-fide-world-chess-championship-game-12
- [ANI] ANI via The Tribune, "World Chess Championship: Sindarov wins Game 12 in style with queen sacrifice, Gukesh in must-win situation…": https://www.tribuneindia.com/news/chess-errors/world-chess-championship-sindarov-wins-game-12-in-style-with-queen-sacrifice-gukesh-in-must-win-situation-for-remaining-two-games · same ANI text: https://thenewsmill.com/2026/12/sindarov-extends-lead-to-7-5-after-queen-sacrifice-win-over-gukesh/ · ANI original (403 for me): https://www.aninews.in/news/sports/others/world-chess-championship-sindarov-wins-game-12-in-style-with-queen-sacrifice-gukesh-in-must-win-situation-for-remaining-two-games20261208231828/
- [Deccan/PTI] Deccan Chronicle (PTI), "Sindarov Beats Gukesh in Game 12 to Reach Championship Point in Geneva": https://www.deccanchronicle.com/sports/live-gukesh-looks-to-draw-level-as-crucial-round-12-begins-in-geneva-2012013
- [ChessBase-live] ChessBase, "World Championship: Sindarov wins, now a draw away from overall victory": https://en.chessbase.com/post/world-championship-2026-live
- [UzDaily-1] UzDaily, Anvar Umarov, "Sindarov beats Gukesh in 12th game of title match": https://www.uzdaily.uz/en/sindarov-beats-gukesh-in-12th-game-of-title-match/
- [UzDaily-2] UzDaily, Akbarjon Abrorjonov, "Sindarov calls birthday win over Gukesh best day of his life": https://www.uzdaily.uz/en/sindarov-calls-birthday-win-over-gukesh-best-day-of-his-life/
- [zamin.uz] "A historic step by Javohir Sindarov at the age of 21…": https://zamin.uz/en/sport/229268-a-historic-step-by-javohir-sindarov-at-the-age-of-21-he-struck-the-world-champion-again.html
- FIDE official game page (empty when fetched): https://worldchampionship.fide.com/game12
- ESPN India daily live page (listing only, no game-12 content): https://www.espn.in/espn/story/_/id/50714913/gukesh-vs-sindarov-game-12-world-chess-championship-shooting-nationals-pvl-continue-indian-sports-live-december-8

Checked but not about game 12 (do not cite for game 12)
- https://zamin.uz/en/sport/229223-sindarov-revealed-which-move-by-gukesh-put-him-in-a-difficult-position.html (game 10)
- https://kiosknews.app/article/707a089093e3f798 (Times of India, game 6)
- https://thechessmind.substack.com/p/world-championship-game-12-aa5 (2024 Ding–Gukesh)
- https://chessenginelab.substack.com/p/engine-analysis-of-games-10-12-from (2024)
