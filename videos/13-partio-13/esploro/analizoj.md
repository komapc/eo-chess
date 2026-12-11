# Game 13 — Sindarov–Gukesh ½–½: published expert analysis (move by move)

Compiled 11 Dec 2026, 08:38–08:50 UTC by the clock (`date -u`), ≈13.5 h after the game. This **supplements**
`raporto.md` (compiled ≈3 h after the game) and does not repeat its engine numbers, clocks or
press-agency quotes; see that file for those.

## Sources and how far to trust them

| Tag | Source | How read | Trust |
|---|---|---|---|
| **[FIDE]** | Yannick Pelletier, "Javokhir Sindarov is the new World Champion", fide.com, posted 10 Dec 23:27 UTC — https://www.fide.com/javokhir-sindarov-is-the-new-world-champion/ | raw text via WordPress API (`/wp-json/wp/v2/posts?slug=…`) | **verbatim** |
| **[TWIC]** | Mark Crowther, annotated PGN `wch26_13.pgn` (Annotator "Crowther,Mark") — https://theweekinchess.com/assets/files/pgn/wch26_13.pgn | raw file (WebFetch saved the bytes); full text in the Appendix | **verbatim** |
| **[TWIC-art]** | Mark Crowther, "Sindarov is the new World Chess Champion but only after surviving a real fight in game 13", 10 Dec — https://theweekinchess.com/twic-news-feed/sindarov-is-the-new-world-chess-champion-but-only-after-surviving-a-real-fight-in-game-13 | WebFetch **summary** only | quotes **not checked** against raw text |
| **[CC]** | NM Anthony Levin, Chess.com full game-13 report, "Updated: Dec 10, 2026, 3:13 PM" — https://www.chess.com/news/view/2026-fide-world-chess-championship-game-13 | WebFetch extraction (curl → 403); the extractor refused full verbatim and gave short quotes | **not checked against raw HTML.** Wording drifted between two extractions (28...Bc1 "very annoying" vs "extremely annoying") |

Chess.com says GM Rafael Leitão "analyzes the game below", but his notes are in a JS game viewer
(library collection `game-of-the-day-4FX9kRVg`) that WebFetch cannot read. **Leitão's annotations:
not accessible.** Hikaru's recap is only linked (kick.com/gmhikaru), not quoted.

All TWIC/FIDE lines quoted below were checked for legality with python-chess
(`.venv`): the FIDE 55.Qxd1 line and the TWIC 16.Nh4 / 18.Nh4 / 56...Bf8 lines in full. For the
11.Nbd2 and 15.Be3 reference games only the opening moves were checked. Chess.com's "30...Ra7 31.Qe3 fork" is also confirmed: 31.Qe3 attacks
**a7 (rook) and h6 (pawn)**.

---

## 1. Opening: 2.c3, 8...a6, 9.Bxc6+

**Why the Alapin / ceremonial move**
- [FIDE] "The ceremonial first moves were played today by the 12th Women's World Champion
  Alexandra Kosteniuk and John Fernandez, President of the US Chess Federation. In a curious
  coincidence, the moves they selected, 1.e4 c5, were exactly the same as those played by the
  contenders a few moments later. Facing the Sicilian Defense, Sindarov opted for the so-called
  Alapin Variation, widely regarded as a solid way of avoiding the usual complications of the Open
  Sicilian. As another interesting detail, Alexandra Kosteniuk is herself a specialist in this
  system and has played it more often than Gukesh and Sindarov combined."
- [TWIC] `2. c3 {A solid choice.}`
- [CC] Levin: "1.e4 from Sindarov was predictable." · "Sindarov's choice of the Alapin Variation
  also should have been expected." · "The opening has lately been used in 'must-draw' situations
  with White." · "it is the first time an Alapin Sicilian has been played in a world championship
  match." (The "first time" claim is Chess.com's own; **not verified** here.)
- **Nice link for the video:** TWIC's side line 11.Nbd2 quotes **Kosteniuk–Sjugirov, Titled
  Tuesday blitz 2021, 0–1**: the same Alapin structure, played by the woman who made the
  ceremonial move.

**Move order and 8...a6**
- [TWIC] `7... Bd7 {is the major alternative.}` (to 7...cxd4).
- [CC] Levin: "Gukesh went for a sideline with 8...a6, and after five moves, he reached an
  important crossroads." · "The commentators showed various ways White could either force trades
  or get an advantage." (Which ways is not quoted.)
- [FIDE] "One thing became apparent from the opening moves: Gukesh seemed better prepared than his
  opponent, who started spending considerable time on his moves quite early on."

**9.Bxc6+**
- [FIDE] "Following the exchange of bishop for knight on move nine, Gukesh obtained the long-term
  advantage of the bishop pair, while Sindarov enjoyed more space."
- [TWIC] gives `10... Bg4 $1` (a good move) with no comment on 9.Bxc6+.
- [CC]: 9.Bxc6+ is not mentioned.
- **Gukesh on the opening** (press conference, FIDE paraphrase): "the Indian GM said he was
  satisfied with how the opening had turned out, as the position offered prospects for a long
  fight without allowing White to kill the game."

## 2. 13...d5 and the novelty

- [TWIC] `13. Ne4 d5 {This is more combative than dxe5. This was Black's first serious think.
  (7½ minutes)} (13... dxe5)`
- [FIDE] "Gukesh's first lengthy think came after 13.Ne4, as he decided to close the pawn
  structure in the centre with d5."
- [CC] Levin: "The world champion chose the most double-edged option, 13...d5?!" · "reaching a
  French Defense type of pawn structure where the bishop on h5 has gotten out of the pawn chain."
  · "Objectively, this gave White an advantage, but Sindarov did not play the critical 16.Nh4
  (with the idea of pushing f4-f5) several moves later." · "Still, the position was equal."
- **Novelty: TWIC marks `15. Bg5 $146` (N), not 13...d5.** The predecessor is
  `15. Be3 Nc4 16. Qa4 Qb6 17. Rfc1 Rc8 …` in **Panagiotakos, N (2042)–Tsangaropoulos, S,
  Ambelokipi op, 76th Athens 2007 (5), ½–½, 44 moves**. So the position after 14...Bg6 had
  occurred before, in an amateur game that the Lichess masters DB does not hold (possibly by
  transposition; TWIC does not give its move order). This answers `raporto.md` Open question 2:
  **by TWIC's database, the first new move is White's 15.Bg5.**
- **Disagreement on 13...d5:** Chess.com gives "?!" and says it gave White an objective edge.
  TWIC calls it "more combative" and gives it no mark. FIDE is neutral. Sesse gives +0.08
  (`raporto.md`).

**White's missed chance on move 16** (Chess.com and TWIC agree)
- [TWIC] `16. Rc1 $6 $11 (16. Nh4 c5 17. Nxg6 hxg6 18. Ne2) 16... h6 $1`
- [CC] "the critical 16.Nh4 (with the idea of pushing f4-f5)". The idea: the knight hits the g6
  bishop, and f4-f5 opens the kingside.

## 3. 17...Nc4, 18.Qe2?!, 19.b3, and the bishop pair

- [CC] Levin: "Gukesh blitzed out the strong 17...Nc4 and Sindarov responded 18.Qe2?!" · "Black
  was slightly better—about to win the pure bishop pair and nearly 20 minutes up on the clock."
- [TWIC] `18. Qe2 $6 (18. Nh4 Bh7 19. Nh5)`. Here the knight goes on to h5 against g7. Sesse's PV
  in `raporto.md` follows it (…19.Nh5 Nxb2 20.Qg4 Bd3 21.Nxg7+). Only the knight jump to h4 is
  shared with move 16, where TWIC's line is Nxg6 and Ne2 and Chess.com's idea is f4–f5.
- **19.b3 and the 17-min think:** [TWIC] `19. b3 {Sindarov spent 17m 46s.}`. **No source explains
  what he was deciding.**
- [TWIC] `20. Qxe3 O-O (20... Ba3)`: TWIC gives 20...Ba3 as an alternative without comment.
  21...Rfc8: "Gukesh spent 12 minutes 31 seconds."
- **Gukesh on his plan** [CC]: "If I get ...c5 in the ideal scenario, I might just completely
  take over, which kind of happened in the game."
- **How the bishop pair went: two framings.**
  - [FIDE] "after some natural but arguably suboptimal moves by Sindarov, Black gained the upper
    hand. Gukesh astutely gave up his bishop pair in order to achieve the freeing advance 24…c5.
    After 25 moves, the Indian had the better pawn structure, more active pieces and a 25-minute
    advantage on the clock. Aware of the seriousness of the situation, …"
  - [CC] "Sindarov found a line that forced Gukesh to give up his bishop pair, but the Indian
    still had a long-lasting advantage."
  - Both describe 22.Nf4 Bh7 23.Nd3 Bxd3: FIDE stresses Gukesh's choice (for ...c5), Chess.com
    stresses Sindarov's manoeuvre. Use both: Sindarov forced the question, Gukesh traded
    willingly to get ...c5.
- **26...Ba3!**
  - [TWIC] `26... Ba3 $8 {There is only one move for a real advantage here. Sindarov said this
    was not a position he wanted at all. Just no prospects for him. He said he was just trying to
    lose as slowly as possible.}`
  - [CC] "after 26...Ba3, White could not trade off all the rooks, and in the worst-case
    scenario, Black would dominate the c-file."
  - **Arturs Neiksans** (Chess.com co-host, paraphrased, not a direct quote): "the subtle threat
    of ...Ra7 to ...Rc7", that is, doubling on the c-file so White cannot contest it.

## 4. 28.g4 and the 39-minute 28...g6

- **What 28.g4 was:**
  - [FIDE] "Sindarov played the pseudo-active 28.g4."
  - [CC] "28.g4?! sent Gukesh into the longest think of the match at 39 minutes and 48 seconds."
    Gukesh himself called 28.g4 a "very good practical try" (CC; only this phrase is given).
- **What Gukesh was calculating:**
  - [FIDE] "This move had a huge psychological impact on Gukesh, who spent almost 40 minutes
    pondering a possible attack by White and how he should react to it."
  - [CC] "28...Bc1! would have been extremely annoying, but Gukesh saw lines where White
    survived." (wording "very annoying" in a second extraction)
  - So he considered at least the active 28...Bc1 and rejected it.
- **What he should have played: three different suggestions.**
  - [FIDE] "His answer, 28…g6, was logical, but one might have expected him to remain indifferent
    to White's kingside demonstration and instead play the more consistent 28…a5. The idea was to
    exchange queens after 29.g5 Qa6, reaching an endgame that would have been very unpleasant for
    Sindarov."
  - [TWIC] `28. g4 g6 {Played rather unhappily after 39 minutes 48 seconds.} (28... a5)`
  - [CC] 28...Bc1!
  - FIDE and TWIC agree on 28...a5. Chess.com prefers 28...Bc1.
- **The cost of the think** [FIDE]: "In any case, when one spends so long immersed in thought, it
  is easy to lose the thread of the game. This had happened to Gukesh on several occasions during
  the match, and he was not immune to it this time either. Generally speaking, in this type of
  position, Black should rather seek to keep the rooks on the board. Gukesh's concrete approach may
  have led him to believe otherwise." · "After a few more hesitant moves, he allowed the exchange
  of rooks. Sindarov's queen and knight managed to establish control over the centre while
  maintaining some looming threats against the black king."
- **Why 30...Bf8 and not 30...Ra7** [CC]:
  - After 29.Re1 a5 30.Kg2, White's setup with Re2 and Rc2 is called "slightly passive".
  - Black wanted 30...Ra7, but "it's hit with the fork 31.Qe3". Confirmed: Qe3 hits a7 and h6.
  - So Gukesh played 30...Bf8 first. That gave White time to bring the rook to the c-file, and
    "Black could no longer avoid the exchange of rooks."
  - Chess.com's extraction numbered this "32.Re1 Ra7 33.Rc2", but the game is 31.Re2 Ra7
    32.Rc2 Rc7 33.Rxc7. Use the game score's numbers.

## 5. Moves 36–54: 36...g5, 41.Nd6, 42...Qc3, 43...Qxe5, 45.Qd7, 46.Nxf7, the d-pawn

- **36...g5:** none found.
- **37.Nb5:** [TWIC] "Sindarov spent 11 minutes 35 seconds." No explanation.
- **39.Qf3:** [TWIC] "The worst seems over for Sindarov but Gukesh continues to create problems."
- **41.Nd6:** none found.
- **42.Qe2 / 42...Qc3, the turning point:**
  - [FIDE] "Both contenders reached the time control in a position where it seemed that White had
    everything under control. But on move 42, Sindarov retreated his queen to e2, allowing Black's
    queen to penetrate to c3 and threaten the e5-pawn."
  - [CC] "Sindarov's 42.Qe2 turned out to be a critical decision that determined the path the rest
    of this game would take." · "he ultimately had to give up his knight for several pawns."
  - [TWIC] `42... Qc3 {Gukesh spent 12 minutes 34 seconds.}`. No mark on 42.Qe2.
  - Engines (`raporto.md`) say 0.00 throughout, so this is a "critical decision" in a practical
    sense, not an objective error. None of the three calls 42.Qe2 a mistake with a "?".
- **43.Qb5 / 43...Qxe5 (the pawn grab):** none found.
- **45.Qd7 and 48.Nd8:** [FIDE] "The challenger pulled himself together and found the only way to
  stay in the game, coming up with excellent resources such as 45.Qd7 and 48.Nd8." **New: 48.Nd8
  is praised.** FIDE gives no reason. From the score: the knight heads for e6 (50.Nxe6), and from
  there it reaches g5 (55.Nxg5+). That is my reading, not FIDE's.
- **46.Nxf7:** none found.
- **The d-pawn run:** no move-by-move comment anywhere. [CC] notes only the "newly promoted queen
  on d1 (the only pawn promotion in this match)". **Confirmed:** `data/wcc2026.pgn` (13 games) has
  exactly one promotion, 54...d1=Q. So "the only promotion of the whole match" is safe for the
  script.

## 6. 54...d1=Q: avoiding the repetition

- **Why Gukesh deviated from the repetition:** none found as a written explanation. All sources
  take it as obvious: Gukesh had to win.
- **Underpromotion 54...d1=R:** **none found.** It is absent from the raw FIDE text and the TWIC
  PGN. The Chess.com and TWIC-article extractions did not surface it, but those extractors were
  not asked about it directly.
- [TWIC] no comment on 54...d1=Q.

## 7. 55.Nxg5+?, 56...Bf8!! missed, 56...Qe4+, 57.f3!, 58.Qc2+!, 59.h4!

**55.Nxg5+ vs 55.Qxd1**
- [TWIC] `55. Nxg5+ $2 {Strictly an error but it proved very hard for either side to see.}`
- [FIDE] "With time running short amid all these hair-raising complications, and realising that
  his knight was doomed anyway, Sindarov made the understandable mistake of taking a pawn with
  check. The computer indicates that 55.Qxd1 Qxe6 56.Qd3+ Qg6 57.Qc4 would have allowed him to hold
  the position. The Uzbek GM had also considered this variation during the game, feeling that it
  would be difficult for Black to make progress. However, he saw no reason not to grab a third pawn
  in exchange for the knight."
- [CC] "Sindarov's decision to include 55.Nxg5 before capturing the newly promoted queen on d1...
  was a mistake."
- **Sindarov's own reasoning (via FIDE):** the knight was lost anyway, so why not take a third
  pawn for it? He had seen 55.Qxd1 and judged it holdable too. That is the human "why".
- Note that FIDE's 55.Qxd1 line, 55...Qxe6 56.Qd3+ Qg6, matches Sesse's line in `raporto.md`.

**56...Bf8!!: why it is strong**
- [CC] Gukesh "had to find the only move 56...Bf8!! to punish it."
- **Gukesh** [CC], full sentence from a third extraction: "The only thing is I could have paused
  and thought for a while, but I still am not sure I would have found ...Bf8, which is just a very
  computerish win."
- [TWIC] variation: `(56... Bf8 {the engines like this move very much indeed but there is most
  certainly no clear win yet.} 57. Qd7+ (57. Qd3+ Kg7 58. Qd7+ Be7) 57... Kh6)`
- **No human explanation of WHY Bf8 wins was found.** TWIC's lines show the mechanism:
  - The bishop drops back from g7 to f8. That frees g7 for the king and puts the bishop on the
    f8–a3 diagonal (the queen stays centralised on e5).
  - Against checks on the 7th rank it interposes on e7 (…Be7), and the king hides on h6.
  - In `raporto.md`'s Sesse line it blocks on d6 instead.
- **TWIC's caution matters:** "most certainly no clear win yet", so use "big chance", not "won".
- **Gukesh's self-assessment:** [CC] "I don't really think I can blame myself." ·
  "Sometimes it's just humanly hard to understand what kind of stuff is winning and what is a
  draw." Note: ABC (`raporto.md`) has "what kind is a draw".

**56...Qe4+: why it was natural, and what Gukesh missed**
- [FIDE] "With eleven minutes remaining on his clock and presented with a golden opportunity,
  Gukesh quickly replied with the natural queen check on e4. He later admitted that he had missed
  both the strong alternative 56…Bf8! for himself, and White's saving resource 59.h4, which
  Sindarov played in the game."
- [TWIC] `56... Qe4+ $2 {After the game Gukesh said he could hardly blame himself for missing
  56...Bf8!. He had in fact seen the position a long way ahead and missed something quite subtle;
  there was no guarantee that if he had spent longer he would have found the right idea. That
  said, Gukesh took only 12 seconds over this decision with just over 11 minutes left on his
  clock, which is fast in any circumstance.}`
- [CC] "after 56...Qe4+, we got an endgame with White having three pawns for a piece, but Black
  still having a real chance at winning on demand." · Gukesh "had already calculated up to
  56...Qe4+, and from afar he missed the only move 57.f3!."
- **Disagreement on what he missed:**
  - Chess.com: 57.f3.
  - FIDE and TWIC: 59.h4. TWIC: "the move … that he'd missed much earlier"; FIDE: "White's saving
    resource 59.h4".
  - ABC (`raporto.md`): f3.
  - Both may be true. Safe video wording: "he had prepared 56...Qe4+ long before and did not see
    White's only defences, f3 and h4".
- **Why it was natural** (synthesis of FIDE and TWIC):
  - It is a check, the "natural" move.
  - Gukesh had planned it "a long way ahead".
  - He played it in 12 s, from momentum rather than a fresh look.
  - Bf8, a quiet bishop retreat in a position full of queen checks, is the "computerish" move.

**57.f3!, 58.Qc2+!, 59.h4!**
- [TWIC] `57. f3 $8 {57.f3! was forced and after this it turns out Black has really no more
  chances. Sindarov was only sure on move 66 he was definitely going to draw though.}`
- [TWIC] `58. Qc2+ $8`. **New: TWIC also marks 58.Qc2+ as the only move.**
- [TWIC] `59. h4 $8 {This is the move that ruins everything for Gukesh and that he'd missed much
  earlier. It is the only move that doesn't lose.}`
- [CC] "59.h4!! was a brilliant pawn sacrifice to open up the black king." · "Sindarov found
  several only moves to defend with perfection."
- **So by TWIC there are 3 only moves in a row: 57.f3, 58.Qc2+, 59.h4.**

## 8. The final phase (Q+B vs Q+4P) and the end

- [CC] "From there, Sindarov eliminated the black a-pawn, and although it looked like the white
  king was unsafe…" (the extractor says the article goes on that no mate existed; not quoted).
- [TWIC] `63. Qe1 {Sindarov spent 7 minutes 16 seconds.}`
- **66.f4: when Sindarov knew** (three sources agree):
  - [FIDE] "He later confessed that he only became confident about the outcome after playing
    66.f4, when he felt that all the ensuing variations could be calculated concretely."
  - [TWIC] `66. f4 {Only here was Sindarov was sure he was going to hold this.}` [sic]
  - [TWIC-art] (summary) Sindarov: "Only after f4. Only after f4."
  - [CC] "It was only after he played 66.f4 that Sindarov knew for sure he would draw this game and
    earn the title."
- [FIDE] "From there, the Uzbek GM managed to secure the draw with a series of precise moves."
- **How it ended: a conflict.**
  - [CC] "Before ending the game in a draw by threefold repetition, and thus ending the match,
    Gukesh smiled to himself."
  - `raporto.md` counted the final position only twice and found three agency reports of a draw
    by agreement. Chess.com's "threefold repetition" is loose wording, or the players agreed in
    view of the coming repetition. **Keep "agreed a draw in a perpetual-check position"**. The
    "Gukesh smiled to himself" detail is usable.
- **Count conflict:** [FIDE] fact sheet "Game length: 68 moves". The PGN, TWIC (PlyCount 137) and
  Lichess all give **69**. FIDE is off by one.

## 9. Big-picture verdicts

**On the game**
- [FIDE] lede: "In view of his convincing victory in the previous game, many expected him to
  achieve this goal without too much difficulty. Gukesh Dommaraju, however, came remarkably close to
  winning this penultimate game".
- [TWIC-art] title: "… but only after surviving a real fight in game 13". The summary says Crowther
  found the game hard to annotate ("indicative notes").
- [CC] "Although he lost the match, Gukesh put up a memorable fight."

**Sindarov on Gukesh**
- [CC] "Normally, after two losses in a row, to come back and play that strong, I've never seen
  someone like him."
- [FIDE] He "thanked his opponent for his kindness after each and every game and said he had
  learned a great deal from him during the match. He also praised Gukesh's resourcefulness,
  particularly with the black pieces, and admitted that the last four days of the match had been
  especially stressful."

**Sindarov on himself**
- [CC] He lost only four of 68 classical games this year, one of them in this match: "I didn't
  lose any stupid games. This makes me proud".
- [TWIC-art] (summary) says "4 of 60 games". The counts differ; unverified.
- [CC] His goal: "to become the best chess player in the world."

**Gukesh**
- [CC] "It's kind of sad and relieving at the same time."
- [TWIC-art] (summary): Sindarov is "super consistent" and "just a pleasure to watch".
- [TWIC-art] (summary): the last two years were "probably the most challenging" of his life; no
  commitment to a 2028 title tilt.
- [TWIC-art] verdict (summary): Gukesh's reputation was enhanced, despite one serious blunder and
  one poor plan that cost him two games.

**Sportsmanship (FIDE, good for the video's ending)**
- "Before even answering his first question, Gukesh turned to Sindarov to congratulate him on his
  title, praise his outstanding performance and wish him every success as the new World Champion."
- "After Gukesh had finished answering his questions, he left the stage to Sindarov and graciously
  made his way to the Fan Zone to meet the spectators who had stayed until the end of this
  fascinating game. His gesture was a fitting demonstration of the old sporting maxim: 'Win with
  grace and lose with dignity.'"

**Logistics** (closes `raporto.md` Open question 3) [FIDE]
- "the 14th game will not be played. Instead, both contenders will attend interviews and fulfil
  other media commitments on Friday, 11 December, at the Fondation Martin Bodmer".
- "The closing ceremony will take place at CERN on Saturday, 12 December, at 6 pm."

---

## Disagreements at a glance

| Point | Source A | Source B |
|---|---|---|
| First new move | TWIC: **15.Bg5 N** (2007 predecessor) | `raporto.md` (Lichess masters): 13...d5 |
| 13...d5 | CC: "?!", gave White an edge | TWIC: "more combative than dxe5", no mark |
| Bishop pair | FIDE: Gukesh "astutely gave up" it for 24...c5 | CC: Sindarov "forced" it |
| Better than 28...g6 | FIDE/TWIC: 28...a5 (FIDE: 29.g5 Qa6, queen trade) | CC: 28...Bc1! |
| Gukesh missed… | CC (and ABC): 57.f3 | FIDE, TWIC: 59.h4 |
| End of game | CC: "threefold repetition" | `raporto.md`: agreement; position occurred only twice |
| Length | FIDE fact sheet: 68 moves | PGN/TWIC/Lichess: 69 |
| Sindarov's 2026 losses | CC: 4 of 68 classical | TWIC-art (summary): 4 of 60 |

## Not found anywhere (as of 2026-12-11 08:50 UTC)

- 36...g5, 41.Nd6, 43.Qb5, 43...Qxe5, 46.Nxf7: no human comment.
- 54...d1=R (underpromotion): not mentioned anywhere.
- A human explanation of *why* 56...Bf8 works (beyond "computerish" and TWIC's lines).
- What Sindarov weighed in his 17:46 on 19.b3.
- Written game-13 quotes from Svidler, Leko, Anand, Hikaru, Caruana, Giri or Kramnik.

## Not yet published / not processed (last checked 2026-12-11 08:50 UTC)

- **ChessBase India full report:** https://www.chessbase.in/news/world-championship-2026-game-13-report
  → **404**. The breaking-news page says "The full report will be published soon".
- **ChessBase India press-conference article:**
  https://www.chessbase.in/news/gukesh-and-sindarov-press-conference-after-game-13 → **404**.
- **ChessBase (en.chessbase.com):** **unreachable** (DNS SERVFAIL for all `*.chessbase.com` on
  this machine, curl and WebFetch alike). Web search does not index a game-13 post yet. Unknown,
  not absent. Expected URLs: `/post/world-championship-2026-13` and maybe a Daniel King analysis
  `/post/world-championship-2026-analysis-daniel-king-13` (pattern from game 12).
- **Chess.com Leitão annotations:** exist (per the article) but sit in a JS viewer and were not
  readable.
- **Lichess:** the round PGN carries only the three automated comments already in `raporto.md`
  ("Inaccuracy. Nh4 / Qxd1 / Bf8 was best."). The round and tour pages have no human annotations.
  `blog.lichess.org` was skipped (403).
- **Other press:** five web searches (08:45–08:50 UTC) found no new game-13 pieces from Indian
  Express, Sportstar, Hindustan Times, kun.uz, UzDaily or zamin.uz with new move explanations,
  and no written Anand, Svidler, Leko, Hikaru, Giri or Kramnik quotes. The search index is still
  dominated by 2024 Ding–Gukesh "game 13" pages, so this is an index lag, not proof of absence.
- **Videos found but not transcribed.** YouTube's caption endpoint returned 0 bytes (bot gate).
  Titles were checked via oEmbed. The video descriptions were read and are boilerplate (event,
  players, place, dates), with no analysis.
  - **Press conference**, FIDE: https://www.youtube.com/watch?v=v9ni9YS4SoE ("Press Conference |
    Game 13 | …", 42:40, published 10 Dec 21:01 UTC).
  - **Recap by Peter Svidler**, FIDE: https://www.youtube.com/watch?v=ThzmySajwcs ("Recap | Game 13
    | …", 45:01, published 10 Dec 22:44 UTC). This is the most likely source of the missing
    explanations for Bf8, d1=R, 36...g5 and 41.Nd6.
  - **FIDE official live stream** (Svidler/Leko): https://www.youtube.com/watch?v=aGN2HJmBmEA.
    **Correction to `raporto.md`:** `jy9zFKhW7as` is **ChessBase India's** stream ("Gukesh vs
    Sindarov | Game 13 | … | ChessBase India"), not FIDE's.

---

## Appendix: TWIC annotated PGN (verbatim, Mark Crowther)

Source: https://theweekinchess.com/assets/files/pgn/wch26_13.pgn (fetched 11 Dec ≈08:40 UTC).
`$146` = novelty, `$8` = only move, `$1` = good move, `$2` = mistake, `$6` = dubious, `$11` = equal.

```
[Event "WCh 2026"]
[Site "Geneva SUI"]
[Date "2026.12.10"]
[Round "13.1"]
[White "Sindarov, Javokhir"]
[Black "Gukesh, D."]
[Result "1/2-1/2"]
[Annotator "Crowther,Mark"]
[ECO "B22"]
[WhiteElo "2782"]
[BlackElo "2710"]
[PlyCount "137"]
[EventDate "2026.11.24"]
[Source "Mark Crowther"]

1. e4 c5 2. c3 {A solid choice.} Nf6 3. e5 Nd5 4. Nf3 Nc6 5. d4 d6 6. Bc4 Nb6 7. Bb5 cxd4 (7... Bd7 {is the major alternative.}) 8. cxd4 a6 9. Bxc6+ bxc6 10. O-O Bg4 $1 11. h3 (11. Nbd2 e6 12. Qc2 Rc8 13. Qd3 a5 14. Ne4 d5 15. Ng3 Be7 16. h3 Bxf3 17. Qxf3 O-O 18. Qg4 Kh8 19. f4 f5 20. exf6 Bxf6 21. Be3 Nc4 22. Bf2 Nxb2 23. Qe2 Nc4 24. Qxe6 Bh4 25. Rae1 Nd2 26. Nf5 Bxf2+ 27. Rxf2 Ne4 28. Rb2 Re8 29. Qf7 Rc7 30. Nd6 Rf8 31. Qe6 Nxd6 32. Re5 Nc4 {0-1 Kosteniuk,A (2474)-Sjugirov,S (2663) Titled Tuesday intern op 01st June Chess.com INT blitz 2021 (3)}) 11... Bh5 12. Nc3 e6 13. Ne4 d5 {This is more combative than dxe5. This was Black's first serious think. (7½ minutes)} (13... dxe5) 14. Ng3 Bg6 {[#]} 15. Bg5 $146 (15. Be3 Nc4 16. Qa4 Qb6 17. Rfc1 Rc8 18. Qb3 Be7 19. Nd2 Qxb3 20. axb3 Nxe3 21. fxe3 Bb4 22. Nf3 a5 23. Ne2 O-O 24. Nc3 Bh5 25. Ne1 Bg6 26. Nc2 Bxc2 27. Rxc2 c5 28. Rac1 cxd4 29. exd4 f6 30. exf6 gxf6 31. Nb5 Rxc2 32. Rxc2 e5 33. Rc7 Rb8 34. Nc3 Rd8 35. Ne2 Bd6 36. Rc6 exd4 37. Nxd4 Be5 38. Ne6 Rd6 39. Rxd6 Bxd6 40. Kf2 Be5 41. Ke3 Bxb2 42. Nc7 Kf7 43. Nxd5 Ke6 44. Nb6 Ba3 {½-½ Panagiotakos,N (2042)-Tsangaropoulos,S Ambelokipi op 76th Athens 2007 (5)}) 15... Qd7 16. Rc1 $6 $11 (16. Nh4 c5 17. Nxg6 hxg6 18. Ne2) 16... h6 $1 17. Be3 Nc4 18. Qe2 $6 (18. Nh4 Bh7 19. Nh5) 18... Be7 19. b3 {Sindarov spent 17m 46s.} Nxe3 20. Qxe3 O-O (20... Ba3) 21. Ne2 Rfc8 {Gukesh spent 12 minutes 31 seconds.} 22. Nf4 Bh7 23. Nd3 Bxd3 24. Qxd3 c5 25. dxc5 Bxc5 26. Rc2 Ba3 $8 {There is only one move for a real advantage here. Sindarov said this was not a position he wanted at all. Just no prospects for him. He said he was just trying to lose as slowly as possible.} 27. Rxc8+ Qxc8 28. g4 g6 {Played rather unhappily after 39 minutes 48 seconds.} (28... a5) 29. Re1 a5 30. Kg2 Bf8 31. Re2 Ra7 32. Rc2 Rc7 33. Rxc7 Qxc7 34. Qb5 Bb4 35. Qe2 Kg7 36. Nd4 g5 37. Nb5 {Sindarov spent 11 minutes 35 seconds.} Qc6 38. a4 Kg8 39. Qf3 {The worst seems over for Sindarov but Gukesh continues to create problems.} Bf8 40. Qe3 Bg7 41. Nd6 Qc7 42. Qe2 Qc3 {Gukesh spent 12 minutes 34 seconds.} 43. Qb5 Qxe5 44. Qe8+ Kh7 45. Qd7 d4 46. Nxf7 Qe4+ 47. Kg1 d3 48. Nd8 Qe1+ 49. Kg2 d2 50. Nxe6 Qe4+ 51. Kh2 Qe5+ 52. Kg2 Qe4+ 53. Kh2 Qe5+ 54. Kg2 d1=Q 55. Nxg5+ $2 {Strictly an error but it proved very hard for either side to see.} hxg5 56. Qxd1 Qe4+ $2 {After the game Gukesh said he could hardly blame himself for missing 56...Bf8!. He had in fact seen the position a long way ahead and missed something quite subtle; there was no guarantee that if he had spent longer he would have found the right idea. That said, Gukesh took only 12 seconds over this decision with just over 11 minutes left on his clock, which is fast in any circumstance.} (56... Bf8 {the engines like this move very much indeed but there is most certainly no clear win yet.} 57. Qd7+ (57. Qd3+ Kg7 58. Qd7+ Be7) 57... Kh6) 57. f3 $8 {57.f3! was forced and after this it turns out Black has really no more chances. Sindarov was only sure on move 66 he was definitely going to draw though.} Qd4 58. Qc2+ $8 Kh6 59. h4 $8 {This is the move that ruins everything for Gukesh and that he'd missed much earlier. It is the only move that doesn't lose.} gxh4 60. Qc1+ Kh7 61. Qg5 Bf6 62. Qxa5 Be5 63. Qe1 {Sindarov spent 7 minutes 16 seconds.} Qb2+ 64. Kf1 Qh2 65. Qe4+ Kg7 66. f4 {Only here was Sindarov was sure he was going to hold this.} Qh3+ 67. Kf2 Qg3+ 68. Kf1 Qh3+ 69. Kf2 1/2-1/2
```
(Headers trimmed: GameId, EventRounds, EventCountry and team tags omitted; moves and comments unchanged.)
