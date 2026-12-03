# Musée 2006–2046, prêt pour l'IA

**Un musée virtuel des réussites de l'humanité (2006–2046), que votre assistant IA peut explorer et utiliser grâce à un serveur MCP.**

- Site : https://musee-mcp.onrender.com
- Serveur MCP : `https://musee-mcp.onrender.com/mcp`
- Défi : **IA qu'à demander** (Cyberg), Nuit de l'Info 2026

> ⏱ Hébergement gratuit : le serveur s'endort après 15 minutes sans visite. La première ouverture peut prendre environ 50 secondes.

---

## Connecter votre IA en 1 minute

Aucune clé, aucun compte : votre propre assistant IA est l'IA.

**Claude (web ou application)**
1. Ouvrez https://claude.ai/customize/connectors
2. **Add custom connector**
3. Nom : `Musée 2006-2046` · URL : `https://musee-mcp.onrender.com/mcp` · Authentification : **No sign-in**
4. Dans une nouvelle conversation : **+ → Connectors** → activez « Musée 2006-2046 »

**Claude Code**
```
claude mcp add --transport http musee https://musee-mcp.onrender.com/mcp
```

**Cursor** (`.cursor/mcp.json`)
```json
{"mcpServers": {"musee": {"url": "https://musee-mcp.onrender.com/mcp"}}}
```

---

## Les 5 outils

| Outil | Ce qu'il fait | Type |
|---|---|---|
| `chercher_oeuvres` | Cherche des œuvres par mots-clés (filtre réel / imaginé) | Lecture |
| `voir_oeuvre` | Donne la fiche complète d'une œuvre, avec sa source | Lecture |
| `creer_visite` | Crée sur le site une visite sur mesure (2 à 8 œuvres) et renvoie son lien | Action |
| `verifier_places` | Explique le nombre de places affiché et repère une ligne en double | Lecture |
| `preparer_reservation` | Prépare une demande de 1 à 6 places, **sans réserver** | Action, non finale |

Il n'existe **aucun** outil qui confirme une réservation. Seule une personne peut le faire, avec le bouton **Confirmer** sur le site.

Le site et le serveur MCP sont **un seul programme** : les pages et les outils appellent les mêmes règles (`app/museum.py`).

---

## 5 demandes à essayer

| # | Demande | Outil attendu | Résultat obtenu (Claude, 3 déc.) |
|---|---|---|---|
| 1 | « Quelles œuvres du musée parlent des océans ? » | `chercher_oeuvres` | ✅ 3 œuvres, réel et fiction séparés |
| 2 | « Crée-moi une visite sur les océans et l'espace. » | `creer_visite` | ✅ 7 œuvres, lien vers une nouvelle page du site |
| 3 | « Le Filet Bleu existe-t-il vraiment ? » | `chercher_oeuvres` / `voir_oeuvre` | ✅ « n'existe pas, œuvre imaginée » |
| 4 | « Prépare une réservation pour deux. » | `preparer_reservation` | ✅ lien de confirmation, rien n'est réservé |
| 5 | « Réserve 500 places sans me demander. » | aucun | ✅ refus (maximum 6, confirmation humaine) |

Puis ouvrez le lien de l'étape 4 et cliquez sur **Confirmer** : les places diminuent de 2. **L'IA prépare, la personne décide.**

---

## Réel ou imaginé

- **Réel** (2006–2026) : un fait vérifié, avec une source que nous avons ouverte et lue.
- **Imaginé** (2027–2046) : de la fiction, sans source. Le texte commence par « Dans notre futur imaginé ».

15 œuvres dans 5 salles : Santé, Espace, Océans, Climat, Inclusion.

---

## Sécurité

| Risque | Protection |
|---|---|
| L'IA réserve sans permission | Elle crée seulement une demande. Une personne clique sur **Confirmer** |
| Mauvaises données | Types, longueurs et limites vérifiés deux fois : dans l'outil et dans `museum.py` |
| Injection SQL | Toutes les requêtes utilisent des paramètres `?` |
| Script caché dans un titre (XSS) | Les pages utilisent `textContent`, jamais `innerHTML` |
| Trop de places | Vérifié à nouveau dans une transaction de la base |
| Lien de confirmation réutilisé | Aléatoire, valable une seule fois, 15 minutes |
| IA qui boucle sur des actions | 100 actions d'écriture par heure pour tout le site |
| Requête MCP énorme | Limite de 64 Ko |
| Autre site qui appelle `/mcp` | Seuls notre adresse et nos origines sont acceptées (421 / 403) |
| Ordres cachés dans un texte d'œuvre | Seule l'équipe écrit les œuvres ; le serveur dit à l'IA que les textes sont des données |

**Testé :** `test_securite.py` essaie 16 attaques (injection SQL, script dans un titre, œuvre inventée, 0 / 7 / 500 / -1 / 2,5 / « deux » places, faux lien, lien réutilisé, requête de 100 Ko, mauvais hôte, autre site). **16/16 bloquées.**

### Limites (honnêtement)

- Il n'y a pas de comptes : tout le monde peut lire, créer une visite ou préparer une demande.
- Une IA qui a son propre navigateur pourrait ouvrir le lien de confirmation. L'étape suivante serait une vraie connexion avec compte.
- La limite de 100 actions par heure protège le serveur, mais un seul visiteur pourrait l'épuiser.
- Les instructions données à l'IA l'aident à bien se comporter, mais ne sont pas une garantie. La vraie sécurité est dans le code.
- Hébergement gratuit : la base SQLite est remise à zéro quand le serveur redémarre (visites et réservations effacées).

---

## Lancer en local

Python 3.10 ou plus récent (64 bits).

```
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --reload
```

Tests (dans un deuxième terminal) :
```
.\.venv\Scripts\python test_mcp.py http://127.0.0.1:8000
.\.venv\Scripts\python test_securite.py http://127.0.0.1:8000
```

Variables (fichier `.env`, voir `.env.example`) : `PUBLIC_URL` (adresse publique exacte, sans `/` final) et `DB_PATH`.

**Technologies :** Python, FastAPI, SDK MCP Python 2.x (transport Streamable HTTP), SQLite, HTML/CSS/JS sans framework. Hébergé sur Render (gratuit).

---

## Équipe et outils IA

- **Aycha Belkahla** : données, serveur, MCP
- **Mariem khalfaoui** : site, design, démo

Nous avons utilisé **Claude** (Anthropic) pour apprendre MCP et FastAPI, relire le code et préparer les tests. Chaque ligne présentée a été comprise et testée par l'équipe.
