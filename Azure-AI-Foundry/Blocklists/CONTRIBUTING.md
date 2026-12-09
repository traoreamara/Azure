# Contributing / Contribuer

*English below · [Français](#français)*

## English

Contributions are welcome: new patterns, new lists, false-positive reports and
documentation fixes.

### Propose a pattern

1. Open an issue with the **Blocklists: new pattern** template, or go straight to a pull request.
2. Edit `tools/build.py`, **not** the CSV files: they are generated.
3. Add your pattern to the right list as `(pattern, is_regex, description)`.
4. Add at least one sample that **must be blocked** (`block`) and one realistic sample
   that **must not be blocked** (`allow`).
5. Run the tests, which also regenerate the CSV files:

   ```bash
   python3 tools/build.py
   ```

6. Commit both `tools/build.py` and the regenerated `csv/` files, then open a pull request
   with the **blocklists** template.
   To load it, add `?template=blocklists.md` (or `&template=blocklists.md`) to the
   pull request creation URL.

### Rules for patterns

- 128 characters maximum per pattern (Azure AI Content Safety limit).
- Use `(?i)` when case must be ignored. Do not use `^` or `$` anchors (unreliable in streaming).
- Avoid look-behind and other advanced constructs: the regex engine used by Foundry is not documented.
- **Country-specific patterns must be exhaustive or absent.** A format that only exists in
  some countries (national ID, national phone numbers…) is accepted only as a list that
  covers every country. Partial coverage gives a false sense of protection.
- Never put a real secret or real personal data in samples. Use fake values.
- Prefer few false positives over many matches: every pattern ends up blocking real users.

### Report a false positive

Open an issue with the **Blocklists: false positive** template, with the list name, the
pattern and the text that was wrongly blocked (anonymised).

### CSV format

UTF-8, comma-separated, header `pattern,isRegex,description`. See the [README](README.md).

### Licenses

By contributing, you agree that your contributions to the lists (`csv/`, and the list data
in `tools/build.py`) are released under [CC0 1.0](LICENSE-CC0), and your contributions to
the scripts (`tools/`) under the [MIT license](LICENSE-MIT).

---

## Français

Les contributions sont bienvenues : nouveaux motifs, nouvelles listes, signalements de
faux positifs et corrections de la documentation.

### Proposer un motif

1. Ouvrez une issue avec le modèle **Blocklists: new pattern**, ou proposez directement une pull request.
2. Modifiez `tools/build.py`, **pas** les fichiers CSV : ils sont générés.
3. Ajoutez le motif dans la bonne liste sous la forme `(motif, is_regex, description)`.
4. Ajoutez au moins un exemple qui **doit être bloqué** (`block`) et un exemple réaliste
   qui **ne doit pas l'être** (`allow`).
5. Lancez les tests, qui régénèrent aussi les CSV :

   ```bash
   python3 tools/build.py
   ```

6. Committez `tools/build.py` et les fichiers `csv/` régénérés, puis ouvrez une pull
   request avec le modèle **blocklists**.
   Pour le charger, ajoutez `?template=blocklists.md` (ou `&template=blocklists.md`)
   à l'URL de création de la pull request.

### Règles pour les motifs

- 128 caractères maximum par motif (limite d'Azure AI Content Safety).
- Utilisez `(?i)` quand la casse doit être ignorée. N'utilisez pas les ancres `^` et `$` (peu fiables en streaming).
- Évitez le look-behind et les constructions avancées : le moteur regex de Foundry n'est pas documenté.
- **Un motif propre à un pays doit être exhaustif ou absent.** Un format qui n'existe que
  dans certains pays (identifiant national, téléphone national…) n'est accepté que sous
  forme de liste couvrant tous les pays. Une couverture partielle donne une fausse
  impression de protection.
- Ne mettez jamais de vrai secret ni de vraie donnée personnelle dans les exemples.
- Préférez peu de faux positifs à beaucoup de détections : chaque motif bloque de vrais utilisateurs.

### Signaler un faux positif

Ouvrez une issue avec le modèle **Blocklists: false positive**, en indiquant la liste, le
motif et le texte bloqué à tort (anonymisé).

### Format CSV

UTF-8, séparateur virgule, en-tête `pattern,isRegex,description`. Voir le [README](README.fr.md).

### Licences

En contribuant, vous acceptez que vos contributions aux listes (`csv/` et données des
listes dans `tools/build.py`) soient publiées sous [CC0 1.0](LICENSE-CC0), et vos
contributions aux scripts (`tools/`) sous [licence MIT](LICENSE-MIT).
