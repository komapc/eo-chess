# Game 13 — Javokhir Sindarov – Gukesh D, ½–½ (research report)

Compiled 10 Dec 2026, ≈21:50–22:30 UTC (11 Dec, local time). The game ended at **20:23 CET (19:23 UTC)**: the
Lichess broadcast round has `finishedAt` 1796930588912. So this was compiled about 3 hours after the game.
At that time:

- **Chess.com:** only a flash report ("This is a flash report. Come back soon to read the full article
  here!"). Rechecked at ≈22:15 UTC and it was still a flash report.
- **FIDE:** no game-13 report yet. The newest post in the WordPress feed is from 19:17 UTC, about U7–17
  rapid and blitz. The game-12 report had appeared 20:25 UTC on 8 Dec.
- **TWIC:** no game-13 article in the news feed (the newest is game 12). `wch26_13.pgn` returns
  **404**, so **no Crowther annotations yet**. curl gets a 406 from mod_security there, so the 404
  came from WebFetch.
- **ChessBase (en.chessbase.com):** **unreachable**, because DNS failed for both curl and WebFetch. That
  does not mean nothing was published.
- **ChessBase India:** only a "Breaking News" stub with no game analysis and no quotes.
- **Lichess blog:** not tried (it returns 403).

The press-conference quotes below come from **ABC News (Australia)**, **IANS**, **ANI** and **RevSportz**.
I haven't checked them against the video. See "Open questions" for what to recheck.

**Evaluation conventions** (same as the game-12 report):

- All scores are **from White's (Sindarov's) point of view**, so negative means Black (Gukesh) is better.
- **Sesse:** analysis.sesse.net history archive, Stockfish dev on 64 cores. I fetched every ply with
  `tools/sesse_historio.py` and got 128 of 138 positions. Missing plies: 25.dxc5, 27.Rxc8+, 27...Qxc8,
  28.g4, 33.Rxc7, 46.Nxf7, 53.Kh2, 56.Qxd1, 63...Qb2+, 67...Qg3+.
- **Cloud:** Lichess cloud eval (multiPV).
- **L-eval:** the `%eval` values in the Lichess broadcast PGN. These are shallower.
- "Sesse alt." are Sesse's refutation lines for the other moves. They are shallow (depth 12–28) and only
  show which moves lose. The raw dumps are in the scratchpad, not in the repo.

---

## Basics

| | |
|---|---|
| Event | FIDE World Championship Match 2026 ("Salesforce FIDE World Championship Match 2026"), game 13 of max. 14 |
| Date / place | Thursday 10 Dec 2026, Fondation Martin Bodmer, Cologny (Geneva), Switzerland. Start 15:00 CET (14:00 UTC; round `startsAt` 1796911200000) [L-tour; FIDE-regs 4.6.1] |
| White | **Javokhir Sindarov** (UZB, challenger, 2782) [L-pgn] |
| Black | **Gukesh D** (IND, defending champion, 2710) [L-pgn] |
| Result | **½–½ after 69 moves (137 plies).** The last move was 69.Kf2. It was a **draw by agreement**, not by a claimed repetition; see Key moment 10. |
| Opening | **Sicilian Defence, Alapin Variation (2.c3), ECO B22** [L-pgn] |
| Duration | ≈5 h 23 min (14:00 → 19:23 UTC) [L-tour timestamps]. kun.uz: "The final game lasted more than five hours." |
| Final clocks | Sindarov **4:34**, Gukesh **2:20** [L-pgn; the Lichess broadcast API gives the same] |
| Match result | **Sindarov wins 7½–5½ and is World Champion** with a game to spare. Confirmed by Chess.com, Reuters/NBC, IANS, ANI, kun.uz, zamin.uz, ChessBase India and Wikipedia. |
| Title wording | Chess.com flash: "GM Javokhir Sindarov is officially the 19th undisputed world champion of chess after holding 18th World Champion Gukesh Dommaraju to a draw in game 13" |
| Game 14 | **Not played.** FIDE-regs 4.4.1: "The player who scores 7.5 points or more wins the World Championship Match. No further games shall be played." Wikipedia's schedule says "Game 14 (Not required; cancelled)" and "Tie-breaks (Not required; cancelled)". |
| Closing ceremony | Scheduled for **12 Dec** [FIDE-regs 4.6.1]. Note to 4.6.1: "If the winner is decided in less than fourteen (14) games … the Organiser and FIDE can agree to re-schedules the Closing Ceremony for an earlier date." Wikipedia: "the closing ceremony may be moved forward." **The actual date is not confirmed** (Open question 3). |
| Prize money | **My calculation**, from FIDE-regs 4.5.2(a): "Each player shall receive two hundred thousand (200,000) USD for each game won … The remaining balance of the prize fund shall be split equally". Sindarov won 3 games (600k) and Gukesh 1 (200k). The rest, 2.5M − 0.8M = 1.7M, is split 850k each. That gives **Sindarov US$1,450,000, Gukesh US$1,050,000**, "net of any applicable local taxes" (4.5.1). The 1.3M/1.2M split in 4.5.2(b–c) does not apply. zamin.uz did the same arithmetic before the game: "If today's game ends in a draw, his total prize will amount to approximately $1.45 million." **No official FIDE figure seen yet.** |

**Match results** (from the Lichess broadcast headers and move counts in `data/wcc2026.pgn`):

| G | Date | White | Black | Result | Moves | Opening (Lichess name) | Score S–G |
|---|---|---|---|---|---|---|---|
| 1 | 24 Nov | Sindarov | Gukesh | ½ | 38 | Ruy Lopez, Berlin | ½–½ |
| 2 | 25 Nov | Gukesh | Sindarov | ½ | 20 | London System | 1–1 |
| 3 | 26 Nov | Sindarov | Gukesh | ½ | 60 | Ruy Lopez, Berlin | 1½–1½ |
| 4 | 28 Nov | Gukesh | Sindarov | ½ | 34 | Petrov, Modern Attack | 2–2 |
| 5 | 29 Nov | Sindarov | Gukesh | 1–0 | 47 | King's Indian Attack | 3–2 |
| 6 | 30 Nov | Gukesh | Sindarov | 0–1 | 25 | Sicilian, Hyperaccelerated Dragon | 4–2 |
| 7 | 2 Dec | Sindarov | Gukesh | ½ | 48 | French, Exchange | 4½–2½ |
| 8 | 3 Dec | Gukesh | Sindarov | ½ | 41 | English, Symmetrical | 5–3 |
| 9 | 4 Dec | Sindarov | Gukesh | ½ | 41 | Modern Defence | 5½–3½ |
| 10 | 6 Dec | Gukesh | Sindarov | ½ | 43 | Petrov, Nimzowitsch Attack | 6–4 |
| 11 | 7 Dec | Sindarov | Gukesh | 0–1 | 68 | King's Indian Attack | 6–5 |
| 12 | 8 Dec | Gukesh | Sindarov | 0–1 | 33 | Petrov, Nimzowitsch Attack | 7–5 |
| 13 | 10 Dec | Sindarov | Gukesh | ½ | **69** | **Sicilian, Alapin** | **7½–5½** |

**PGN.**

- The game is in `data/wcc2026.pgn` with clocks.
- Its moves are identical to https://lichess.org/api/broadcast/round/S4C6oJ1k.pgn (checked 22:00 UTC).
- Its `Date` header is correct (2026.12.10).
- It parses with python-chess (137 plies). The final FEN `8/6k1/8/4b3/P3QPPp/1P5q/5K2/8 b - - 6 69` matches
  the final position in Sesse's live log (`esploro/sesse.json`: 0.00, depth 89).
- No `partio-13.pgn` was written to the repo.

---

## Moves & key moments (with move numbers)

Full score:
1.e4 c5 2.c3 Nf6 3.e5 Nd5 4.Nf3 Nc6 5.d4 d6 6.Bc4 Nb6 7.Bb5 cxd4 8.cxd4 a6 9.Bxc6+ bxc6 10.O-O Bg4
11.h3 Bh5 12.Nc3 e6 13.Ne4 d5 14.Ng3 Bg6 15.Bg5 Qd7 16.Rc1 h6 17.Be3 Nc4 18.Qe2 Be7 19.b3 Nxe3 20.Qxe3 O-O
21.Ne2 Rfc8 22.Nf4 Bh7 23.Nd3 Bxd3 24.Qxd3 c5 25.dxc5 Bxc5 26.Rc2 Ba3 27.Rxc8+ Qxc8 28.g4 g6 29.Re1 a5
30.Kg2 Bf8 31.Re2 Ra7 32.Rc2 Rc7 33.Rxc7 Qxc7 34.Qb5 Bb4 35.Qe2 Kg7 36.Nd4 g5 37.Nb5 Qc6 38.a4 Kg8
39.Qf3 Bf8 40.Qe3 Bg7 41.Nd6 Qc7 42.Qe2 Qc3 43.Qb5 Qxe5 44.Qe8+ Kh7 45.Qd7 d4 46.Nxf7 Qe4+ 47.Kg1 d3
48.Nd8 Qe1+ 49.Kg2 d2 50.Nxe6 Qe4+ 51.Kh2 Qe5+ 52.Kg2 Qe4+ 53.Kh2 Qe5+ 54.Kg2 d1=Q 55.Nxg5+ hxg5
56.Qxd1 Qe4+ 57.f3 Qd4 58.Qc2+ Kh6 59.h4 gxh4 60.Qc1+ Kh7 61.Qg5 Bf6 62.Qxa5 Be5 63.Qe1 Qb2+ 64.Kf1 Qh2
65.Qe4+ Kg7 66.f4 Qh3+ 67.Kf2 Qg3+ 68.Kf1 Qh3+ 69.Kf2 ½–½

### TWIC annotations

**Not available at compile time.** https://theweekinchess.com/assets/files/pgn/wch26_13.pgn returned 404,
and the TWIC news feed has no game-13 item. Recheck later (Open question 1).

### Engine evaluation (selected plies)

| After | Sesse (depth) | Cloud | L-eval | Note |
|---|---|---|---|---|
| 8...a6 | +0.17 (46) | | +0.24 | |
| 13...d5 | +0.08 (40) | | +0.52 | first move not in Lichess masters DB (Key moment 1) |
| 17...Nc4 | 0.00 (55) | **18.Nh4 0.00**, 18.Nd2 −0.06, **18.Qe2 −0.65** (d32) | 0.00 | Sesse PV 18.Nh4 Bh7 19.Nh5 Nxb2 20.Qg4 Bd3 21.Nxg7+ |
| **18.Qe2** | −0.27 (46) | | −0.57 | L-pgn: "Inaccuracy. Nh4 was best." |
| 19.b3 | −0.13 (38) | | −0.66 | 17:46 think |
| 21...Rfc8 | 0.00 (46) | | −0.56 | 12:31 think |
| 26...Ba3 | 0.00 (62) | | −0.51 | |
| 28.g4 | (missing) | −0.71 (d21 only) | −0.70 | |
| **28...g6** | −0.18 (61) | | −0.57 | **39:48 think** |
| 30...Bf8 | 0.00 (62) | | −0.50 | |
| 36...g5 | 0.00 (92) | | −0.19 | |
| 40...Bg7 | 0.00 (80) | | 0.00 | time control reached |
| 41.Nd6 | 0.00 (88) | | −0.07 | |
| 42.Qe2 | 0.00 (92) | 42...Qc3 0.00 / 42...Qb6 0.00 (d42) | 0.00 | **Sesse's PV from here is the game itself:** Qc3 Qb5 Qxe5 Qe8+ Kh7 Qd7 d4 Nxf7 |
| 43...Qxe5 | 0.00 (61) | | 0.00 | Black wins the e5 pawn |
| 44...Kh7 | 0.00 (66) | **45.Qd7 −1.77**, Nxf7 −3.58, Qc6 −4.74 (d50) | 0.00 | Sesse alt.: Nxf7 −1.84, Nc8 −3.44, Nb7 −3.97, Kf1 −6.43 (d12). **45.Qd7 is the only move** |
| 45...d4 | 0.00 (90) | | 0.00 | |
| 49...d2 | 0.00 (79) | | 0.00 | |
| 54.Kg2 | 0.00 (71) | | 0.00 | 54...Qe4+ would have been a threefold repetition (Key moment 7) |
| **54...d1=Q** | 0.00 (71) | **55.Qxd1 −0.66**, **55.Nxg5+ −1.47**, 55.Nf8+ −3.89 (d50) | 0.00 | Sesse alt.: Nxg5+ −1.54, Nf8+ −3.52; **the other 26 legal moves are mated in 3–11** |
| **55.Nxg5+?!** | **−1.04 (36)** | | −0.83 | L-pgn: "Inaccuracy. Qxd1 was best." 20 s think |
| 55...hxg5 | **−2.00 (43)** | **−3.20 (d70)** with 56.Qxd1 Bf8 | −0.85 | 56.Qxd1 is forced: Sesse alt. shows all 22 other legal moves mated |
| 56.Qxd1 | (missing) | **56...Bf8 −2.64**, 56...Qe4+ −0.21, 56...Bf6 0.00 (d46) | −0.86 | |
| **56...Qe4+?** | **0.00 (70)** | | −0.26 | L-pgn: "Inaccuracy. Bf8 was best." **12 s think** |
| 56...Qe4+ (alternatives for White) | | (not in cloud) | | Sesse alt. (d13–14): **57.f3** (main line 0.00 d70), Kg1 −2.70, Kh2 −2.70, Qf3 −8.60, Kf1 −11.97, Kg3 −12.11. **57.f3 is the only move** |
| 57.f3 | 0.00 (74) | | −0.08 | 1:50 think |
| 58...Kh6 | 0.00 (85) | **59.h4 −0.12**, Qc6+ −5.14, Kf1 −5.21, Qc4 −5.33 (d46) | 0.00 | Sesse alt.: Qc4 −4.23, Qc6+ −4.34, Kf1 −4.45, the rest lose heavily. **59.h4 is the only move** |
| 59.h4 | 0.00 (79) | | 0.00 | 4:04 think |
| 62...Be5 | 0.00 (94) | | 0.00 | |
| 66.f4 | 0.00 (92) | | 0.00 | |
| 69.Kf2 | 0.00 (89) | | 0.00 | final position |

Summary of the engine picture:

- **Moves 21–54.** Sesse was ≈0.00 throughout. The shallower L-eval showed a small Black edge (≈−0.5) up to
  move 36, then 0.00 from move 40.
- **Moves 55–56: the only real swing.** Sindarov's 55.Nxg5+ left Black **clearly better, size uncertain**:
  Sesse −2.00, but only at d43; the cloud −3.20 / −2.64. Gukesh's 56...Qe4+ (instead of 56...Bf8) gave it
  straight back.
- **What this is.** An engine judgment of "winning chances", **not a proven forced win**. See Open question
  7 on the depth caveats.

### Key moments

1. **Opening: the Alapin, and where it left the database.**
   - Sindarov needed only a draw and chose 2.c3. IANS: "Sindarov chose the anti-Sicilian Alapin Variation,
     avoiding the ultra-sharp, complex open lines." ESPN (Aaditya Narayan), via a summarising fetch rather
     than raw text: the Alapin "is considered very solid and hard for Black to break through".
   - ANI: "Gukesh played 5…d6, a less-played move in the position."
   - **My Lichess masters DB query** shows the position after 5.d4 has 2,466 games: 5...cxd4 2,449,
     **5...d6 only 13**. **But it transposes:** after 7...cxd4 8.cxd4 the position has **2,423** master
     games, because it arises from the main Alapin move orders. So 5...d6 is only a move-order choice.
   - The rarer moves come later:
     - 8...a6: 39 of 2,423 games.
     - 12.Nc3: 1 game (Boudry–Alexakis 2022, 0–1). 12.g4 had 4.
     - **13...d5 is the first move with no predecessor in the masters DB.** Boudry–Alexakis went
       13...h6. Gukesh thought 7:52 on 13...d5.
   - This is a Lichess masters DB result only. Mega/TWIC databases may differ. **No source has named a
     novelty yet.**
   - Gukesh's first ten moves took ≈1 min in total (clock 1:58:57 after 10...Bg4), so he was clearly
     prepared.
   - ANI's extra remark: the Alapin is a line "which former World Champion Magnus Carlsen is famous for".
   - **Gukesh's defences to 1.e4 in this match** (my own reading of the Lichess headers): 1...e5 Berlin
     (games 1, 3), French (7), Modern (9), and now the **Sicilian (13)**. That is four different defences.
     Games 5 and 11 began 1.Nf3/KIA, so they had no 1.e4.
2. **Out of the opening, Black is comfortable.**
   - ANI: "Out of the opening, the Indian GM had the bishop pair and an active knight on c4."
   - The FIDE win predictor, as reported by the Outlook live blog:
     - 20:44 IST (≈16:14 CET, during Sindarov's 17:46 think on 19.b3): "The FIDE win predictor gives D
       Gukesh a 36% chance of winning, while a draw stands at 47%. Javokhir Sindarov is at 17%."
     - 21:05 IST: "The draw is now the most likely outcome, with a 58% chance according to the win
       predictor. D Gukesh has a 36% chance of winning, while Javokhir Sindarov is down to 6%."

     These numbers come only via Outlook and were not checked against FIDE's own feed.
3. **18.Qe2: Sindarov's first inaccuracy.**
   - L-pgn: "Inaccuracy. Nh4 was best." The cloud multiPV before move 18 gives 18.Nh4 0.00, 18.Nd2 −0.06,
     18.Qe2 −0.65. Sesse after 18.Qe2 gives only −0.27.
   - ANI: "On move 18, Sindarov played Qe2, an inaccurate move, giving Gukesh a chance to further improve
     his position."
   - Sindarov played it in 1:04, then **thought 17:46 over 19.b3**. Then came 19...Nxe3 20.Qxe3: Black gave
     up the knight for White's dark-squared bishop and kept the bishop pair. Later trades left B vs N.
4. **28...g6: the 40-minute think.** After 28.g4, Gukesh spent **39:48** on 28...g6 [L-pgn clocks].
   - Clocks: 1:14:08 → 0:34:20. Sindarov had 43:54.
   - **This was the longest think of the whole match.** My scan of all 13 games' Lichess clocks shows the
     next longest is game 1, 17...Bb4 (Gukesh), 36:14.
   - Outlook live blog: "Gukesh has just recorded his longest think of the entire World Championship match,
     spending 39 minutes on his 28th move." ANI: "Sindarov played 28. g4, after which Gukesh thought for
     about 40 minutes and replied with g6."
   - **Why so long:** **no source explains it.** L-eval −0.70 → −0.57 and Sesse −0.18 after 28...g6, so the
     move cost nothing on the board.
   - It cost on the clock. Gukesh had **34:20 for 12 moves**, and at move 39 he was down to **5:29**.
5. **30...Bf8 and the queen-and-minor-piece middlegame.**
   - ANI: "After 30…Bf8, Gukesh lost the slight advantage he had. Despite that, following the trade of
     rooks, Gukesh was the one pressing for an edge in the position." The engines barely move here: L-eval
     −0.61 → −0.50, Sesse −0.06 → 0.00. So "lost the slight advantage" is ANI's reading of a very small
     shift.
   - 33.Rxc7 Qxc7 left queen + knight vs queen + dark-squared bishop.
6. **36...g5, 37.Nb5 and the time scramble before move 40.**
   - 36...g5 (4:39 think, leaving 10:39) is 0.00 by Sesse (d92), L-eval −0.50 → −0.19. **No human source
     comments on it.** It is the pawn that 55.Nxg5+ later captured.
   - Sindarov spent **11:35 on 37.Nb5** and was down to 8:38. Before move 40 the clocks were Sindarov
     **7:46** (after 39.Qf3) and Gukesh **5:29** (after 39...Bf8).
7. **41.Nd6 … 43...Qxe5 and the d-pawn race (moves 41–54).**
   - The knight's raid:
     - 41.Nd6 (5:16 think) took the knight deep into Black's camp.
     - After 42.Qe2, Gukesh thought **12:34** on 42...Qc3 (leaving 16:09).
     - 43.Qb5 (7:06) Qxe5: Black won the e5 pawn.
   - Commentary:
     - Outlook called **42.Qe2** "a slight misstep" that let Gukesh "capitalise with Qc3, putting added
       pressure on the e5 pawn".
     - **Engines disagree.** Sesse gives 0.00 at depth 92, and its main line from 42.Qe2 is the game's own
       continuation through 46...Qe4+.
     - IANS: Gukesh "missed a pawn move (f3) after opening up the position with 42...Qc3". This sentence
       seems garbled; the f3 point belongs to move 57 (see 8 below).
   - 44.Qe8+ Kh7 **45.Qd7!**
     - ANI: "On move 45, Sindarov found the only move Qd7".
     - The engines confirm it is the only move. Sesse alternatives are ≤ −1.84. Cloud: Qd7 best by 1.8
       pawns over 45.Nxf7.
     - He played it in **6 s**.
   - The race: 45...d4 46.Nxf7 Qe4+ 47.Kg1 d3 48.Nd8 Qe1+ 49.Kg2 d2 50.Nxe6.
     - The knight ate f7 and e6 while the d-pawn ran to d2.
     - Sesse stayed at **0.00 throughout** (depth 67–95).
   - **The repetition trap:**
     - 50...Qe4+ 51.Kh2 Qe5+ 52.Kg2 Qe4+ 53.Kh2 Qe5+ 54.Kg2 brought the position after 50...Qe4+ (and
       52...Qe4+) up twice.
     - My python-chess check: **54...Qe4+ would have been its third occurrence**, so a draw could have been
       claimed, which would have clinched the title.
     - So Gukesh *had* to deviate to keep any chance. He did, with **54...d1=Q** (6 s).
     - kun.uz: Gukesh "created a dangerous passed pawn and even promoted a second queen".
8. **55.Nxg5+?! and 56...Qe4+?: the missed chance (THE moment of the game).**
   - **After 54...d1=Q**, only 3 of White's 29 legal moves avoid mate (Sesse; the other 26 are mated in
     3–11):
     - **55.Qxd1**: Sesse 0.00 (d71), cloud −0.66. Sesse's line is 55...Qxe6 56.Qd3+ Qg6.
     - **55.Nxg5+**: Sesse −1.04 to −1.54, cloud −1.47.
     - 55.Nf8+: −3.52.
     - He played **55.Nxg5+ in 20 s** (19:21 left).
   - After 55...hxg5 56.Qxd1 (forced), material was **Q + B + 2P (a5, g5) vs Q + 5P (a4, b3, f2, g4, h3)**.
     Sesse gave −2.00 (d43) and the cloud −3.20 (d70). The engine move was **56...Bf8!**: cloud −2.64.
     Sesse's line (d43) is 56...Bf8 57.Qd3+ Kg7 58.Qd7+ Kh6 59.Qc6+ Bd6, and the cloud gives the same line
     plus 60.Qc8 Bb4 61.Kf1. The king hides on h6 and the bishop blocks the checks from d6, so White runs
     out of checks. Black is left with an extra piece against 3 pawns, and White's king is exposed. This
     interpretation is mine, from the engine lines.
   - Gukesh played **56...Qe4+ in 12 s** (11:17 left). After it, **57.f3! is the only move**. Sindarov
     found it in 1:50, and the engines went back to 0.00.
     - Evidence: Sesse's alternatives are Kg1/Kh2 −2.70, Qf3 −8.60, Kf1/Kg3 ≈ −12. Those are only depth
       13–14, and this position is not in the Lichess cloud.
     - The gap is large, so the verdict is probably safe. ABC also calls f3 the saving move.
   - Human sources:
     - **ANI:** "On move 55, Sindarov made an inaccurate move and gave Gukesh a chance to steal the game;
       however, he missed it by playing 56…Qe4+, instead of Bf8."
     - **IANS:** "Gukesh also missed a bishop move (...Bf8), which could have won him the game."
     - **ABC:** "Gukesh believed he had a chance to play for a win after his 56th move, where he put his
       queen on e4. But Sindarov found a simple but difficult to play pawn move to f3, which was a
       terrific defensive move and made sure Gukesh did not have any winning chances." Also: "Gukesh said
       he had calculated he had a winning chance, but missed Sindarov's pawn push to defend." (This is
       ABC's paraphrase; his direct words are in Quotes.)
     - RevSportz instead frames 55.Nxg5+ as a find: "Sindarov, however, found 55.Nxg5+". **The engines say
       55.Qxd1 was better.**
     - On "whether 55.Qxd1 was better": **yes, by every engine**. It kept 0.00 at once without allowing
       ...Bf8. But 55.Nxg5+ did not lose by force either. Neither the L-pgn %eval nor Sesse marks it as
       worse than "inaccuracy"/−1.5.
9. **59.h4!: the second only move.**
   - After 57...Qd4 58.Qc2+ Kh6, **59.h4 is the only move**. Cloud: h4 −0.12, everything else ≤ −5.14.
     Sesse: 0.00 (d85), alternatives ≤ −4.23.
   - Sindarov thought **4:04** (13:38 left).
   - ANI: "on move 59, he again played the critical h4". IANS: "his 59th move (59.h4) strengthened his
     defence".
   - After 59...gxh4 60.Qc1+ Kh7 61.Qg5 Bf6 62.Qxa5 Be5 (Sesse 0.00, d94), White has **Q + 4P (a4, b3, f3,
     g4) vs Q + B + h-pawn**.
   - Note: the brief's "queen-and-bishop vs queen" leaves out White's four pawns.
10. **How the draw happened: agreement after the perpetual.**
    - 63.Qe1 (7:16 think, leaving Sindarov 4:50) Qb2+ 64.Kf1 Qh2 65.Qe4+ Kg7 66.f4 Qh3+ 67.Kf2 Qg3+ 68.Kf1
      Qh3+ 69.Kf2.
    - **The final position (after 69.Kf2) had occurred only twice** (also after 67.Kf2). The position after
      66...Qh3+ / 68...Qh3+ had also occurred twice. So a threefold repetition had **not** yet happened; it
      would have needed 69...Qg3+ 70.Kf1 Qh3+.
    - The game therefore ended **by agreement**, which is legal after Black's 40th move [FIDE-regs 4.3]:
      - RevSportz: "After 69 moves, Gukesh could not force a win and the players agreed to a draw".
      - kun.uz: "The players eventually agreed to a draw".
      - ABC: "After Sindarov played his 69th move, and a draw was certain, the pair shook hands to conclude
        the world championship match."
    - The final Sesse snapshot is 0.00 (d89) with a perpetual-check PV: 69...Qg3+ 70.Ke2 Qh2+ 71.Kf1 Qh3+
      72.Ke1.
    - `faktoj.md` says "ничья по соглашению (так по PGN; проверить)". That is now **confirmed** by three
      reports plus the repetition count.

---

## Clock/time trouble

The time control is 120 min for 40 moves, then +30 min, with +30 s per move from move 41 [FIDE-regs;
L-tour `tc`]. A think time is the difference between the clocks on consecutive own moves, plus any
increment.

| After move | Sindarov (W) | Gukesh (B) |
|---|---|---|
| 10 | 1:52:49 | 1:58:57 (moves 1–10 in ≈1 min) |
| 13 | 1:36:30 (13.Ne4 = 7:23) | 1:50:02 (13...d5 = 7:52) |
| 18 | 1:21:46 | 1:37:57 |
| 19 | **1:04:00 (19.b3 = 17:46)** | 1:37:33 |
| 21 | 1:03:24 | 1:24:23 (21...Rfc8 = 12:31) |
| 28 | 0:43:54 | **0:34:20 (28...g6 = 39:48)** |
| 30 | 0:31:41 | 0:18:02 (30...Bf8 = 8:18) |
| 36 | 0:20:13 | 0:10:39 (36...g5 = 4:39) |
| 37 | 0:08:38 (37.Nb5 = 11:35) | 0:07:44 |
| 39 | **0:07:46** | **0:05:29** |
| 40 (+30 min) | 0:36:35 | 0:33:52 |
| 42 | 0:29:53 | 0:16:09 (42...Qc3 = 12:34) |
| 54 | 0:19:11 | 0:10:34 (54...d1=Q = 0:06) |
| 55 | 0:19:21 (55.Nxg5+ = 0:20) | 0:10:59 |
| 56 | 0:19:46 | 0:11:17 (**56...Qe4+ = 0:12**) |
| 57 | 0:18:26 (57.f3 = 1:50) | 0:10:54 |
| 59 | 0:13:38 (59.h4 = 4:04) | 0:10:56 |
| 63 | 0:04:50 (63.Qe1 = 7:16) | 0:07:15 |
| 67 | **0:03:41** (lowest after move 40) | 0:03:48 |
| 68 | 0:04:09 | **0:02:20** (lowest of the game) |
| 69 (end) | 0:04:34 | 0:02:20 |

- **Longest thinks:** 28...g6 (G) 39:48, 19.b3 (S) 17:46, 42...Qc3 (G) 12:34, 21...Rfc8 (G) 12:31, 37.Nb5 (S)
  11:35, 17.Be3 (S) 9:33, 30...Bf8 (G) 8:18, 29...a5 (G) 8:00. These match `faktoj.md`.
- **Who led on the clock.** Gukesh led for the first half. Outlook at 22.Nf4: "Gukesh now enjoys a lead of
  nearly 30 minutes". The Lichess clocks show 27.7 min after 23.Nd3. **28...g6 wiped that out**, and
  Gukesh was behind from move 28 until 63.Qe1. After that both were under ≈7 min. Sindarov's 7:16 think on
  63.Qe1 briefly gave Gukesh the lead (7:15 vs 4:50), but at the end it was 4:34 vs 2:20.
- **Both players were short before move 40** (7:46 / 5:29). Gukesh's critical 56...Qe4+ was played fast (12 s)
  with ≈11 min on his clock. So it was not forced by the clock, but it was quick. Sindarov's two "only
  moves" took 1:50 (57.f3) and 4:04 (59.h4).
- **Total thinking time** (my sum): Sindarov 2:39:56, Gukesh 2:41:40.

---

## Quotes (players)

All of these are from the **post-game press conference / interviews of 10 Dec**, as transcribed by the
outlets named. **None has been checked against video.** ABC's text is the fullest. IANS has the same
answers, condensed with ellipses (and a typo, "not ot lose").

**Sindarov**, via ABC News (Australia), verbatim from the raw page text:
> "Everyone is playing chess to become world champion, and today I really got it,"

> "It's hard to explain everything I'm thinking because my English isn't perfect, but today I'm very,
> very happy and I want to celebrate it."

> "I'm so tired from this game. It took so much energy, but I'm happy that I managed to play a draw. I
> think today, Gukesh played a fantastic game,"

> "I didn't get the position which I really wanted to play today.
> "And of course, in this position, it's so sad to play with white. [White] doesn't have any single idea
> except to stay and defend. And the only thing what I really try to do is to don't lose very fast, try
> to get some chance and try to be tricky somewhere."

https://www.abc.net.au/news/2026-12-11/javokhir-sindarov-becomes-new-fide-world-chess-champion/107486836

- **IANS variant**, verbatim: "In general, I didn't get the position which I really wanted to play
  today... So sad to play for White... The only thing which I really tried to do was not ot lose very
  fast... try to be tricky somewhere... Gukesh played a fantastic game."
  https://ianslive.in/world-chess-championship-gukesh-comes-out-fighting-as-sindarov-wins-title-with-draw--20261211013837
- **ANI**, partial quotes only: Sindarov "acknowledged that Gukesh played a 'fantastic game.'" … "tried not to
  lose very fast" and "to be tricky."
- **Caution:** Sindarov used almost the same praise after **game 10** ("Today Gukesh played well—a really
  fantastic game from him!", Chess.com game 10, as reported by a search summary). Don't mix them up.

**Gukesh:**
> "I've always fought till the very end in my career, and if I was about to go down, I was going to go
> down with a fight,"

- Source: IANS ("said Gukesh as he congratulated Sindarov on his victory"). The identical wording is in ANI
  via Asianet.
- **RevSportz variant:** "As he mentioned in the press conference, " If I was about to go down, I would go
  down with a fight.""
  https://revsportz.in/sindarov-becomes-world-champion-after-game-13-draw/

> "I don't really think I can blame myself for this. Sometimes it's just humanly hard to understand what
> kind of stuff is winning and what kind is a draw,"

- Source: ABC, in the context of the missed 57.f3 / 56...Bf8 moment. **Single source.**
- **Video framing:** that is Gukesh accepting that the missed ...Bf8 chance was humanly hard to see, not an
  excuse.

**Do NOT use as game-13 quotes:**
- **Game 12:** "I completely lost a sense of danger…" / "I should just take the draw and go home" (TWIC).
  Particle's "Viswanathan Anand saying Gukesh 'lost his sense of danger'" and zamin.uz's "Anand Revealed
  Gukesh's Mistake: 'He Stopped Sensing the Danger'" are also about game 12.
- **Game 12:** Sindarov's "best day of my life" (UzDaily).
- Outlook's pre-game recap line, that Gukesh "should have gone for a draw", is about game 12.

## Quotes (commentators)

- **Official FIDE commentary: GM Peter Svidler and GM Peter Leko** [Outlook live blog; ChessBase India].
  **No verbatim Svidler/Leko lines for game 13 found yet.**
- **Chess.com broadcast:** "Hosted by GMs David Howell and Arturs Neiksans"; "GM Rafael Leitao will analyze
  the game" (Chess.com flash, via WebFetch extraction; curl gets 403). **No verbatim lines from them yet.**
- **Chess.com flash report (NM Anthony Levin)**, extracted by WebFetch and **not** checked in raw HTML:
  - Headline: "👑 Sindarov Crowned 19th Undisputed World Champion With Game To Spare". The same title is
    cited by Wikipedia.
  - "GM Javokhir Sindarov is officially the 19th undisputed world champion of chess after holding 18th
    World Champion Gukesh Dommaraju to a draw in game 13 of the Salesforce FIDE World Championship 2026
    on Thursday."
  - "Gukesh generated serious practical chances to win on demand with the black pieces, but Sindarov
    defended brilliantly to survive the complications."
- **IANS (agency text, unattributed "experts"):** "Many of the chess experts felt Game 13 was one of the best
  they have seen in a World Championship Final Match." **No names**, so don't cite it as a commentator
  quote.
- **ABC** (agency/writer's assessment): "the Uzbek defended magnificently from start to finish, never really
  giving Gukesh the opportunity to seize a lasting advantage."
- **ChessBase India** (Devansh Singh, breaking-news stub): "Sindarov put on a defensive masterclass in Game 13
  to hold Gukesh and seal the championship." It was a photo caption.
- **ESPN** (Aaditya Narayan), via a summarising fetch, not verbatim-checked: Gukesh's preparation gave the
  only real pressure, and the piece ends "The chess world has its new king".
- **Image for the video** (RevSportz, single source, unverified): "As the players left the venue in Geneva,
  rain fell outside. Sindarov walked away wrapped in the Uzbekistan flag".

---

## Context & stats

- **Title.** Sindarov is the **19th undisputed World Chess Champion** (Chess.com, IANS, ANI, kun.uz,
  Wikipedia). Gukesh was the 18th (Chess.com: "18th World Champion Gukesh Dommaraju").
- **Final score 7½–5½.** Sindarov won games 5, 6 and 12, lost game 11, and drew 9.
  - Two of his wins were with Black (6, 12).
  - The match ended **one game early**.
- **Game 13 was the longest game of the match** at 69 moves; game 11 had 68 [L-pgn move counts].
  - 13 games, 567 moves (1,128 plies) in total, ≈43.6 moves per game (my count).
- **"First from Uzbekistan": needs the word "undisputed".**
  - Reuters/NBC: "becoming the 19th player to be crowned world champion and the first from his country".
    kun.uz headline: "Uzbekistan's first world chess champion".
  - **But Rustam Kasimdzhanov (Uzbekistan) was FIDE World Champion 2004–2005** (Wikipedia: "a former FIDE
    World Chess Champion (2004–2005)"), during the split-title era.
  - Safe wording: **"the first *undisputed* world champion from Uzbekistan"**. kun.uz's body text says "the
    first player from Uzbekistan to claim the title" right after "19th undisputed".
- **Age: second-youngest undisputed champion.**
  - Sindarov was born **8 Dec 2005** (Wikipedia infobox; his 21st birthday was game-12 day per Chess.com and
    TWIC). So he won the title at **21 years 2 days** (my calculation).
  - **Gukesh** won in 2024 at **18 years 195 days** (Wikipedia: "the youngest undisputed World Champion").
  - ABC: "the 19th undisputed and second-youngest world champion in history". kun.uz: "At 21, he is also the
    second-youngest undisputed champion in history, behind Gukesh, who won the crown at the age of 18 in
    2024."
  - For comparison (my arithmetic from standard dates, **not fetched in this session**): Kasparov 22 y 210 d
    (b. 13 Apr 1963, title 9 Nov 1985); Carlsen 22 y 357 d (b. 30 Nov 1990, title 22 Nov 2013).
  - **Caveat:** Ruslan Ponomariov won the FIDE (split) title at 18 y 104 d (Wikipedia: "the youngest holder
    of the title … though the title was split"). So the "second-youngest" claim holds only for *undisputed*
    champions.
- **Youngest final ever.** Reuters/NBC: the final was "contested by players with a combined age that was the
  youngest in the event's history". At the start (24 Nov) both were 20: Gukesh b. 29 May 2006, Sindarov
  b. 8 Dec 2005. Compare Ding 32 + Gukesh 18 in 2024. That is plausible, but it is Reuters' claim; I did
  not check it against all past matches.
- **Gukesh's reign** ran from the 2024 match to 10 Dec 2026, about two years. IANS: he became champion "after
  beating China's Ding Liren in Singapore two years back". The exact 2024 date was not checked here.
  Gukesh is 20 (IANS: "Gukesh, 20"). Wikipedia now calls him "the 18th World Chess Champion from 2024 to
  2026".
- **Sindarov's 2025–26 run** (Outlook, ESPN, kun.uz, Wikipedia):
  - won the 2025 FIDE World Cup (Goa);
  - won the 2026 Candidates (Cyprus), with a round to spare;
  - won Olympiad team gold with Uzbekistan (Samarkand 2026);
  - won the world title.

  kun.uz: at the World Cup he "became the youngest winner of the tournament at the time".
- **Switzerland.** Wikipedia: this was "the first time since 2004 that a world chess championship match is
  taking place in Switzerland". That was the 2004 Kramnik–**Leko** match in Brissago. Peter Leko is now an
  official commentator, which is a nice link. The Brissago detail is from memory and **not verified here**.
- **Viewership** (zamin.uz, 10 Dec, citing Sports.kz citing "Chess Watch"; **third-hand, unverified**, and
  measured "even before the match had concluded"):
  - **788,855** peak concurrent viewers, "approximately 28.6 percent higher than the previous record set at
    the 2021 World Championship match";
  - **14.17 million** hours watched, "13.07 percent higher than … 2024";
  - ChessBase India was #1 and Uzbekistan's UzChess #2.
- **Prize money:** see Basics. Computed: **$1.45M Sindarov / $1.05M Gukesh**.
- **Uzbek official reaction** (e.g. President Mirziyoyev): **not found yet** as of compile time. He
  congratulated Sindarov after earlier wins (zamin.uz, kun.uz). Recheck president.uz / kun.uz.

---

## Open questions / conflicting info

1. **Reports to recheck** (none was out at ≈22:15 UTC):
   - Chess.com full article (Levin; Leitão annotations), which should have press-conference quotes and
     commentator lines: https://www.chess.com/news/view/2026-fide-world-chess-championship-game-13
   - FIDE game-13 report: https://www.fide.com/wp-json/wp/v2/posts?per_page=5
   - TWIC article and annotated PGN: https://theweekinchess.com/twic-news-feed ·
     https://theweekinchess.com/assets/files/pgn/wch26_13.pgn
   - ChessBase (DNS failure here): https://en.chessbase.com/post/world-championship-2026-13
   - ChessBase India game-13 report and press conference. Their URL pattern is
     `/news/world-championship-2026-game-13-report` and `/news/gukesh-and-sindarov-press-conference-after-game-13`
     (inferred from games 10–12, not yet live).
   - gazeta.uz `/en/2026/12/10/sindarov-gukesh-13/` returned 404 (their pattern for games 5–12).
2. **Novelty.** The Lichess masters DB points to 13...d5, after Boudry–Alexakis 2022 with 13...h6. ANI points
   to 5...d6 instead, but that transposes to main lines. Wait for TWIC/ChessBase to mark an "N".
3. **Closing ceremony date.** The regs schedule it for 12 Dec, "can … re-schedule … for an earlier date".
   No report gives the actual date or time yet. Same for any official prize figure.
4. **42.Qe2 "slight misstep"** (Outlook) **vs engines 0.00** (Sesse d92 and the cloud). Treat it as the
   blog's opinion. The real swing was at moves 55–56.
5. **IANS "missed a pawn move (f3) after … 42...Qc3"** is garbled. The f3 point is 57.f3 (ABC). IANS also
   says Gukesh "came out with a lot of advantage" from the opening, while the engines show only −0.5 to
   −0.7 around moves 18–28. That is an overstatement.
6. **55.Nxg5+:** RevSportz "Sindarov … found 55.Nxg5+" vs ANI "an inaccurate move" vs the engines (55.Qxd1
   was better). Go with the engines and ANI.
7. **Size of the missed chance.**
   - After 56...Bf8: cloud −2.64 (d46); for the position before it, Sesse −2.00 (d43) and cloud −3.20 (d70).
   - IANS says ...Bf8 "could have won him the game" and ANI says "a chance to steal the game".
   - No source claims a forced win, and no deep Sesse line for 56...Bf8 exists (56.Qxd1 is missing in the
     archive).
   - **Depth caveat.** The Sesse numbers here are soft: −1.04 at d36 and −2.00 at d43, next to d70–95 for
     the plies around them.
   - **Shallow lines in this game run about a pawn too low for White:**
     - 55.Qxd1 reads −1.06 at d28 but 0.00 at d71.
     - 57.f3 reads −1.16 at d14 but 0.00 at d70.
     - The cloud gives 45.Qd7 −1.77 at d50, where Sesse has 0.00 at d92.

     So the true size of Black's edge after 55...hxg5 / 56.Qxd1 is uncertain.
   - **Wording for the video:** "a big, maybe winning, chance". Say "clearly better for Black", not
     "−3.2".
8. **Reuters/NBC errors:**
   - "Sindarov steadied himself with a draw in the next game" (after game 11). Wrong: **he won game 12**.
   - It also says Carlsen "held the crown from 2013 until stepping away … in 2022". In fact he was champion
     until Ding's title in 2023.
   - "first from his country" needs "undisputed" (see Context).
9. **"First Uzbek world champion"** (kun.uz headline, Reuters) vs Kasimdzhanov, FIDE champion 2004. Use
   "first undisputed".
10. **Particle** (an aggregator) says "Uzbekistan its first modern‑era undisputed world champion". The
    "modern-era" wording is odd, since there was never an earlier Uzbek undisputed champion. Don't cite
    Particle.
11. **Quote transcriptions differ** (ABC vs IANS vs RevSportz). Use ABC for Sindarov's long answer and
    IANS/ANI for Gukesh's "go down with a fight". Verify both against the FIDE stream or press-conference
    video when available.
12. **The win-predictor numbers** come only via Outlook's live blog. At 21:05 IST they say "Gukesh 36%" for a
    second time; the source may have mis-copied.
13. **Sesse gaps:** 28.g4 and 56.Qxd1 are missing from the archive. The Sesse alternative lines at moves 45,
    57 and 59 are only depth 12–15, but they agree with the cloud multiPV (d46–50) wherever both exist.

---

## Sources

Primary data
- [L-tour] Lichess broadcast (tour, round timestamps, time control): https://lichess.org/broadcast/fide-world-chess-championship-2026/qfkdt8mn · round API https://lichess.org/api/broadcast/-/-/S4C6oJ1k
- [L-pgn] Game 13 PGN with clocks and %eval: https://lichess.org/api/broadcast/round/S4C6oJ1k.pgn · game page https://lichess.org/broadcast/fide-world-chess-championship-2026/game-13/S4C6oJ1k/KZhwFyVX · local copy `data/wcc2026.pgn` [Round "13"]
- [FIDE-regs] Regulations for the FIDE World Championship Match 2026 (arts. 4.3, 4.4.1, 4.5.1–4.5.3, 4.6.1, 4.17.3): https://doc.fide.com/docs/DOC/2026_2FC_decisions/CM2-2026_06.pdf
- Sesse history archive: https://analysis.sesse.net/history/move<ply>-<FEN>.json (via `tools/sesse_historio.py`) · live final snapshot `videos/13-partio-13/esploro/sesse.json`
- Lichess cloud eval (multiPV): https://lichess.org/api/cloud-eval
- Lichess masters opening explorer: https://explorer.lichess.ovh/masters (queried along the game's moves)

Reports (game 13)
- [CC-flash] Chess.com, NM Anthony Levin, "👑 Sindarov Crowned 19th Undisputed World Champion With Game To Spare" (flash): https://www.chess.com/news/view/2026-fide-world-chess-championship-game-13
- [ABC] ABC News (Australia), "Javokhir Sindarov becomes new FIDE World Chess Champion, defeating Gukesh Dommaraju", 11 Dec 2026 08:10 AEDT: https://www.abc.net.au/news/2026-12-11/javokhir-sindarov-becomes-new-fide-world-chess-champion/107486836
- [IANS] IANS, "World Chess Championship: Gukesh comes out fighting as Sindarov wins title with draw", Geneva, Dec 11: https://ianslive.in/world-chess-championship-gukesh-comes-out-fighting-as-sindarov-wins-title-with-draw--20261211013837
- [ANI] ANI via Asianet Newsable, "Javokhir Sindarov Crowned World Chess Champion After Defeating Gukesh", Dec 11 2026 02:00 IST: https://newsable.asianetnews.com/sports/javokhir-sindarov-crowned-world-chess-champion-after-defeating-gukesh-articleshow-p078ffm
- [Reuters/NBC] Reuters via NBC News, "Uzbekistan's Sindarov beats Gukesh to become 19th world chess champion", 10 Dec 2026 15:00 EST: https://www.nbcnews.com/sports/chess/uzbekistans-sindarov-beats-gukesh-become-19th-world-chess-champion-rcna613943
- [RevSportz] Shourjyani Chatterjee, "Sindarov becomes World Champion after Game 13 draw", 11 Dec 2026: https://revsportz.in/sindarov-becomes-world-champion-after-game-13-draw/
- [kun.uz] "Javokhir Sindarov makes history as Uzbekistan's first world chess champion", 11 Dec 2026: https://kun.uz/en/news/2026/12/11/javokhir-sindarov-makes-history-as-uzbekistans-first-world-chess-champion-64285
- [Outlook] Outlook India live blog (game 13): https://www.outlookindia.com/sports/others/d-gukesh-vs-javokhir-sindarov-live-updates-fide-world-chess-championship-2026-game-13-latest-updates
- [ESPN] Aaditya Narayan, "Sindarov beats Gukesh to become world chess champion" (read via summarising fetch only; curl got 202/empty): https://www.espn.com/chess/story/_/id/50740555/gukesh-sindarov-live-fide-world-chess-championship-2026-game-13-latest-updates
- [CBI] ChessBase India, Devansh Singh, "Breaking News: Javokhir Sindarov Becomes 19th World Chess Champion": https://www.chessbase.in/news/javokhir-sindarov-becomes-19th-world-chess-champion
- [zamin-1] zamin.uz, "Javohir Sindarov — world champion! A new page has been opened in the history of Uzbek chess", 11 Dec: https://zamin.uz/en/sport/229473-javohir-sindarov-world-champion-a-new-page-has-been-opened-in-the-history-of-uzbek-chess.html
- [zamin-2] zamin.uz, "Sindorov closes in on the world championship title and nearly $1.55 million" (prize arithmetic, pre-game), 10 Dec: https://zamin.uz/en/sport/229428-sindorov-closes-in-on-the-world-championship-title-and-nearly-1-55-million.html
- [zamin-3] zamin.uz, "Sindorov and Gukesh's Match Sets Historic Record for Number of Online Viewers", 10 Dec: https://zamin.uz/en/sport/229446-sindorov-and-gukeshs-match-sets-historic-record-for-number-of-online-viewers.html
- [Wiki] Wikipedia, "World Chess Championship 2026" (schedule incl. "Game 14 (Not required; cancelled)", birth dates, prize rules): https://en.wikipedia.org/wiki/World_Chess_Championship_2026
- Particle (aggregator, not citable): https://particle.news/story/sindarov-crowned-world-chess-champion-after-game-13-draw

Records / background
- Wikipedia summaries: https://en.wikipedia.org/wiki/Rustam_Kasimdzhanov (FIDE champion 2004–05) · https://en.wikipedia.org/wiki/Ruslan_Ponomariov (18 y 104 d, split title) · https://en.wikipedia.org/wiki/Gukesh_Dommaraju (youngest undisputed, 18 y 195 d) · https://en.wikipedia.org/wiki/Javokhir_Sindarov
- Game-12 report (birthday, game-12 quotes): `videos/12-partio-12/esploro/raporto.md`

Checked, nothing on game 13 yet
- FIDE news feed (newest 19:17 UTC, unrelated): https://www.fide.com/wp-json/wp/v2/posts?per_page=5
- TWIC news feed: https://theweekinchess.com/twic-news-feed (newest: game 12) · `wch26_13.pgn` 404
- ChessBase: https://en.chessbase.com (DNS failure)
- gazeta.uz: https://www.gazeta.uz/en/2026/12/10/sindarov-gukesh-13/ (404)
- UzDaily special project: https://www.uzdaily.uz/en/special-projects/sindarov-gukesh-2026/ (newest item: game 12; rechecked 22:23 UTC)
- Official site: https://worldchampionship.fide.com/ and `/game13`. Both are a JavaScript app shell with no readable text via curl, so their content is unknown, not empty.
- FIDE feed rechecked 22:23 UTC: still no game-13 post.

Video (not watched)
- FIDE official game-13 stream (Svidler/Leko), embedded by ChessBase India: probably https://www.youtube.com/watch?v=jy9zFKhW7as. It is the embed right after the caption "Game 13 Live Stream by FIDE…", but the title was not checked. The press conference is presumably at its end. ChessBase India's Habitat (Mumbai) stream: https://www.youtube.com/watch?v=4CNbbJEGEO0.
