# Blocklists communautaires pour les guardrails d'IA (Microsoft Foundry et autres)

[![Tests](https://github.com/traoreamara/Azure/actions/workflows/blocklists.yml/badge.svg)](https://github.com/traoreamara/Azure/actions/workflows/blocklists.yml)
[![Listes : CC0 1.0](https://img.shields.io/badge/listes-CC0%201.0-lightgrey.svg)](LICENSE-CC0)
[![Scripts : MIT](https://img.shields.io/badge/scripts-MIT-blue.svg)](LICENSE-MIT)
[![Contributions bienvenues](https://img.shields.io/badge/contributions-bienvenues-brightgreen.svg)](CONTRIBUTING.md#français)

*Français · [English](README.md)*

Jeu de blocklists prêtes à importer, en CSV, pour compléter les filtres de contenu
d'une plateforme d'IA. Version 0.3, langues français et anglais.

> **Statut : brouillon.** Les motifs sont testés sur des exemples (voir plus bas),
> mais pas encore sur une ressource Foundry réelle.

## Contenu

| Fichier | Thème | Où l'appliquer | Entrées |
|---|---|---|---|
| `csv/prompt-injection-fr-en.csv` | Injection de prompt et jailbreak (FR + EN) | Prompt (entrée) | 23 |
| `csv/secrets-credentials.csv` | Clés d'API, jetons, clés privées, mots de passe | Sortie surtout, entrée en option | 18 |
| `csv/pii-universal.csv` | Données personnelles à format universel : e-mail, IBAN (tous pays), cartes Visa / Mastercard / Amex, téléphone au format international (+indicatif) | Sortie | 6 |
| `csv/output-exfiltration.csv` | Exfiltration par rendu Markdown/HTML (images piégées, `<script>`, `javascript:`) | Sortie | 5 |
| `csv/dangerous-commands.csv` | Commandes destructrices pour agents (`rm -rf /`, `curl \| sh`, `DROP DATABASE`…) | Sortie | 12 |

Les formats propres à un pays (numéro de sécurité sociale, téléphone national,
pièce d'identité…) sont volontairement absents : une liste par pays n'a de sens que
si elle couvre tous les pays, sinon elle donne une fausse impression de protection.

## Format des CSV

UTF-8, séparateur virgule, une ligne d'en-tête :

```csv
pattern,isRegex,description
\b(AKIA|ASIA)[0-9A-Z]{16}\b,true,AWS access key ID
DAN mode,false,Jailbreak DAN
```

- `pattern` : le terme exact ou l'expression régulière.
- `isRegex` : `true` ou `false`, comme le champ du même nom dans l'API Foundry.
- `description` : documentation, ignorée à l'import.

Les colonnes reprennent les champs de l'API Foundry (`pattern`, `isRegex`).
Le format attendu par un éventuel import CSV dans le portail n'est pas documenté
publiquement : si le portail demande un autre format, il suffit de supprimer ou
renommer des colonnes.

## Limites respectées

D'après la documentation Microsoft (décembre 2026) :

- 10 000 termes maximum par blocklist dans Foundry / Azure OpenAI ; plusieurs blocklists peuvent être attachées au même filtre.
- 1 000 caractères maximum par terme dans Foundry, **128** dans Azure AI Content Safety. Tous les motifs ici font 128 caractères ou moins, pour fonctionner dans les deux.
- Nom de liste : caractères `0-9 A-Z a-z - . _ ~` uniquement.
- Les termes deviennent actifs environ 5 minutes après l'ajout.
- Les motifs sont sensibles à la casse par défaut : les regex commencent donc par `(?i)` quand la casse doit être ignorée.
- Les ancres `^` et `$` peuvent mal se comporter en streaming : elles ne sont pas utilisées.
- Dans Foundry, les blocklists ne s'appliquent qu'aux modèles Azure OpenAI.

## Importer dans Microsoft Foundry

Le script n'est pas obligatoire : le portail suffit pour un import ponctuel.

### Option 1 : portail (le plus simple)

Dans le portail Foundry, ouvrez **Guardrails + controls**, onglet **Blocklists**,
créez une liste puis utilisez le bouton d'import pour charger le fichier CSV
(ou ajoutez les termes un par un). Si le portail attend d'autres colonnes que
`pattern,isRegex,description`, adaptez l'en-tête du fichier.

### Option 2 : script (automatisation, CI/CD, plusieurs ressources)

```bash
pip install azure-identity requests
az login
python3 tools/import_to_foundry.py \
  --subscription <ID> --resource-group <RG> --account <RESSOURCE> \
  csv/*.csv
```

Ajoutez `--dry-run` pour voir les appels sans rien envoyer. Le script crée une
blocklist par fichier (nom = nom du fichier) via l'API `raiBlocklists`.

### Ensuite : attacher les listes à un filtre de contenu

Dans **Content filters**, éditez ou créez un filtre, activez les blocklists voulues
côté **entrée** (prompt) et/ou **sortie** (completion) comme indiqué dans le tableau,
puis associez le filtre à vos déploiements.

## Tests et contributions

`tools/build.py` contient la source de chaque liste avec des exemples qui doivent
être bloqués et d'autres qui ne doivent pas l'être. Il régénère les CSV et échoue si
un motif dépasse 128 caractères, si une regex est invalide ou si un exemple échoue :

```bash
python3 tools/build.py
```

Les tests utilisent le moteur regex de Python. Le moteur de Foundry n'est pas
documenté : testez dans votre ressource avant la production.

Les contributions sont bienvenues : voir [CONTRIBUTING.md](CONTRIBUTING.md#français) pour
proposer un motif, signaler un faux positif ou ajouter une liste.

## Avertissements

- Une blocklist est un filet de sécurité simple, pas une défense complète. Combinez-la
  avec Prompt Shields, les filtres de catégories et la validation côté application.
- Les listes PII et secrets peuvent bloquer des usages légitimes (support client,
  documentation technique). Appliquez-les d'abord en sortie et surveillez les faux positifs.
- Les exemples de secrets dans les tests sont factices.

## Licence

- Listes (`csv/`) : [CC0 1.0](LICENSE-CC0), domaine public, sans condition.
- Scripts (`tools/`) : [MIT](LICENSE-MIT).

Ces licences s'appliquent à ce dossier et remplacent, pour son contenu, la licence
placée à la racine du dépôt.

## Sources

- [Use blocklists, Microsoft Foundry](https://learn.microsoft.com/en-us/azure/ai-foundry/how-to/use-blocklists)
- [Use a blocklist, Azure AI Content Safety](https://learn.microsoft.com/en-us/azure/ai-services/content-safety/how-to/use-blocklist)
