-- Komentoj sub la blogaj afiŝoj (src/index.js). Nur tio, kio necesas: neniu retpoŝtadreso, neniu foto.
CREATE TABLE uzantoj (
  id INTEGER PRIMARY KEY,
  google_sub TEXT NOT NULL UNIQUE,   -- la konstanta numero de la Google-konto («sub»)
  nomo TEXT NOT NULL,                -- la montrata nomo (komence given_name; ŝanĝebla)
  admin INTEGER NOT NULL DEFAULT 0,
  kreita TEXT NOT NULL
);
CREATE TABLE komentoj (
  id INTEGER PRIMARY KEY,
  afisxo TEXT NOT NULL,              -- /blogo/<afisxo>/
  uzanto INTEGER NOT NULL REFERENCES uzantoj(id) ON DELETE CASCADE,
  teksto TEXT NOT NULL,
  kreita TEXT NOT NULL               -- ISO 8601, UTC
);
CREATE INDEX komentoj_afisxo ON komentoj (afisxo, kreita);
CREATE INDEX komentoj_uzanto ON komentoj (uzanto, kreita);
