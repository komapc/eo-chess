-- La sesia kuketo enhavas uzantoj.id: post «Forigi mian konton» SQLite povus redoni la saman id al nova uzanto,
-- kaj la malnova kuketo (30 tagoj) farus el ĝi la novan uzanton. AUTOINCREMENT neniam reuzas id.
-- La tabeloj estis malplenaj en produktado (komentoj ankoraŭ malŝaltitaj), do ni simple rekreas ilin.
DROP TABLE komentoj;
DROP TABLE uzantoj;
CREATE TABLE uzantoj (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  google_sub TEXT NOT NULL UNIQUE,   -- la konstanta numero de la Google-konto («sub»)
  nomo TEXT NOT NULL,                -- la montrata nomo (komence given_name aŭ «Leganto»; ŝanĝebla)
  admin INTEGER NOT NULL DEFAULT 0,
  kreita TEXT NOT NULL
);
CREATE TABLE komentoj (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  afisxo TEXT NOT NULL,              -- /blogo/<afisxo>/
  uzanto INTEGER NOT NULL REFERENCES uzantoj(id) ON DELETE CASCADE,
  teksto TEXT NOT NULL,
  kreita TEXT NOT NULL               -- ISO 8601, UTC
);
CREATE INDEX komentoj_afisxo ON komentoj (afisxo, kreita);
CREATE INDEX komentoj_uzanto ON komentoj (uzanto, kreita);
