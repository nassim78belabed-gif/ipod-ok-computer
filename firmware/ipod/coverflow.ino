// Cover Flow : une pochette au centre, les voisines assombries de chaque cote
// PREV/NEXT = album precedent/suivant, PLAY = ouvrir l'album, MENU = retour
// Les pochettes decodees restent en PSRAM ; on en decode une par tour de loop() pour que les boutons restent reactifs

#define CF_MAX    64     // pochettes gardees en memoire (39 Ko chacune)
#define CF_Y      40     // haut de la pochette centrale
#define CF_COTE   70     // taille des pochettes voisines
#define CF_VIDE   ((uint16_t *)1)   // repere : cet album n'a pas de pochette JPEG

static std::map<String, uint16_t *> cfImages;

String cfCle(int i) { return lignesArtiste[i] + "|" + lignes[i]; }

uint16_t *cfImage(int i) {
  auto c = cfImages.find(cfCle(i));
  return c == cfImages.end() ? nullptr : c->second;
}

// decode la pochette de l'album i dans une image en memoire
void cfCharger(int i) {
  if (cfImages.size() >= CF_MAX) {
    for (auto &c : cfImages) if (c.second != CF_VIDE) free(c.second);
    cfImages.clear();
  }
  uint16_t *img = (uint16_t *)ps_malloc(POCHETTE_T * POCHETTE_T * 2);
  std::vector<int> pistes = listeMorceaux(lignesArtiste[i], lignes[i]);
  bool ok = false;
  if (img && !pistes.empty()) {
    pochetteDest = img;
    ok = trouverPochette(biblio[pistes[0]], biblio[pistes[0]].apic);
    pochetteDest = nullptr;
  }
  if (!ok) { free(img); img = CF_VIDE; }
  cfImages[cfCle(i)] = img;
}

// garde 75 % de la luminosite (RGB565)
uint16_t cfSombre(uint16_t c) { return c - ((c >> 2) & 0x39E7); }

// copie une pochette dans la toile (reduite a "taille" pixels, assombrie si sombre), avec coupure aux bords de l'ecran
void cfPoser(int i, int x, int y, int taille, bool sombre) {
  uint16_t *img = cfImage(i);
  if (!img || img == CF_VIDE) {
    uint16_t c = couleurArtiste(lignesArtiste[i]);
    if (img == CF_VIDE && taille == POCHETTE_T) noteMusique(*toile, x, y, taille, c);
    else toile->fillRect(x, y, taille, taille, sombre ? cfSombre(c) : c);   // en attendant le decodage
    return;
  }
  uint16_t *dst = toile->getBuffer();
  for (int oy = 0; oy < taille; oy++) {
    const uint16_t *src = img + (oy * POCHETTE_T / taille) * POCHETTE_T;
    for (int ox = 0; ox < taille; ox++) {
      int px = x + ox;
      if (px < 0 || px >= 240) continue;
      uint16_t c = src[ox * POCHETTE_T / taille];
      dst[(y + oy) * 240 + px] = sombre ? cfSombre(c) : c;
    }
  }
}

void composerCoverFlow() {
  Ecran &e = pile.back();
  toile->fillRect(0, HAUT_ENTETE, 240, HAUT_CORPS, C_BLANC);
  if (lignes.empty()) return;
  int yCote = CF_Y + (POCHETTE_T - CF_COTE) / 2;
  if (e.sel > 0) cfPoser(e.sel - 1, -18, yCote, CF_COTE, true);
  if (e.sel + 1 < (int)lignes.size()) cfPoser(e.sel + 1, 188, yCote, CF_COTE, true);
  toile->drawRect(POCHETTE_X - 1, CF_Y - 1, POCHETTE_T + 2, POCHETTE_T + 2, C_GRIS_CLAIR);
  cfPoser(e.sel, POCHETTE_X, CF_Y, POCHETTE_T, false);

  String album = couper(lignes[e.sel], POLICE_GRAS, 228), artiste = couper(lignesArtiste[e.sel], POLICE_LISTE, 228);
  toile->setFont(POLICE_GRAS);
  toile->setTextColor(C_NOIR);
  toile->setCursor((240 - largeurTexte(album, POLICE_GRAS)) / 2, 212);
  toile->print(album);
  toile->setFont(POLICE_LISTE);
  toile->setTextColor(C_GRIS_TEXTE);
  toile->setCursor((240 - largeurTexte(artiste, POLICE_LISTE)) / 2, 236);
  toile->print(artiste);
  toile->setFont(nullptr);
}

void dessinerCoverFlow() {
  composerCoverFlow();
  envoyerToile(HAUT_ENTETE, HAUT_CORPS);
}

// appele a chaque tour de loop() : decode la prochaine pochette manquante (celle du centre d'abord)
void preparerCoverFlow() {
  int sel = pile.back().sel;
  for (int i : {sel, sel - 1, sel + 1}) {
    if (i < 0 || i >= (int)lignes.size() || cfImage(i)) continue;
    cfCharger(i);
    dessinerCoverFlow();
    return;
  }
}
