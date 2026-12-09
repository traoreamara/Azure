#!/usr/bin/env python3
"""Importe un ou plusieurs CSV de blocklists dans une ressource Microsoft Foundry
(Azure OpenAI / AI Services) via l'API Azure Resource Manager.

Prérequis :
    pip install azure-identity requests
    az login   (ou toute autre méthode reconnue par DefaultAzureCredential)

Exemple :
    python3 tools/import_to_foundry.py \
        --subscription <id> --resource-group <rg> --account <ressource> \
        csv/prompt-injection-fr-en.csv csv/secrets-credentials.csv

Le nom de la blocklist est le nom du fichier sans extension (modifiable avec
--prefix). Ajoutez --dry-run pour voir les appels sans rien envoyer.
Après l'import, attachez les blocklists à un filtre de contenu (portail Foundry :
Guardrails + controls > Content filters, ou API raiPolicies).
"""
import argparse
import csv
import pathlib
import re
import sys

API_VERSION = "2024-10-01"
ARM = "https://management.azure.com"
NAME_OK = re.compile(r"^[0-9A-Za-z._~-]+$")


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    items = []
    for i, r in enumerate(rows, 1):
        pattern = r["pattern"]
        is_regex = r.get("isRegex", "false").strip().lower() == "true"
        if not pattern or len(pattern) > 1000:
            sys.exit(f"{path} ligne {i + 1} : motif vide ou > 1000 caractères")
        items.append((f"item-{i:05d}", pattern, is_regex))
    if len(items) > 10000:
        sys.exit(f"{path} : plus de 10 000 entrées")
    return items


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--subscription", required=True)
    ap.add_argument("--resource-group", required=True)
    ap.add_argument("--account", required=True, help="Nom de la ressource Foundry / Azure OpenAI")
    ap.add_argument("--prefix", default="", help="Préfixe ajouté au nom de chaque blocklist")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("csv_files", nargs="+")
    a = ap.parse_args()

    base = (f"{ARM}/subscriptions/{a.subscription}/resourceGroups/{a.resource_group}"
            f"/providers/Microsoft.CognitiveServices/accounts/{a.account}/raiBlocklists")

    session = headers = None
    if not a.dry_run:
        import requests
        from azure.identity import DefaultAzureCredential
        token = DefaultAzureCredential().get_token(f"{ARM}/.default").token
        session = requests.Session()
        headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    def put(url, body):
        url = f"{url}?api-version={API_VERSION}"
        if a.dry_run:
            print("PUT", url, body)
            return
        r = session.put(url, json=body, headers=headers, timeout=60)
        if r.status_code not in (200, 201):
            sys.exit(f"Échec {r.status_code} sur {url} : {r.text}")

    for path in a.csv_files:
        name = a.prefix + pathlib.Path(path).stem
        if not NAME_OK.match(name):
            sys.exit(f"Nom de blocklist invalide : {name}")
        items = read_csv(path)
        print(f"Blocklist {name} : {len(items)} entrées")
        put(f"{base}/{name}", {"properties": {"description": f"Importée depuis {pathlib.Path(path).name}"}})
        for item_name, pattern, is_regex in items:
            put(f"{base}/{name}/raiBlocklistItems/{item_name}",
                {"properties": {"pattern": pattern, "isRegex": is_regex}})
    print("Terminé. Comptez environ 5 minutes avant que les termes soient actifs.")


if __name__ == "__main__":
    main()
