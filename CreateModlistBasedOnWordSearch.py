from datetime import datetime, timedelta, timezone
from atproto import Client, models

# --- KONFIGURATION ---
HANDLE = "kleine-zettel.eurosky.social"
APP_PASSWORD = "abcd-ef1g-2hi3-4j5k"  # Dein App-Passwort hier eintragen
TARGET_URL = "boellerallenachbarntot.de"
# AT-URI der Moderationsliste (muss vom Typ 'modlist' sein) - entsprechend der bereits erstellten Modlist ändern
MOD_LIST_URI = "at://did:plc:DEINE_DID/app.bsky.graph.list/LISTEN_ID"
DAYS_BACK = 48

def main():
    client = Client()
    client.login(HANDLE, APP_PASSWORD)
    print(f"Eingeloggt als {HANDLE}")

    # Zeitstempel für "vor n Tagen" berechnen (ISO-8601 UTC)
    since_date = (datetime.now(timezone.utc) - timedelta(days=DAYS_BACK)).strftime('%Y-%m-%dT%H:%M:%SZ')
    
    found_users = {}  # Speichert DID -> Handle, um Duplikate zu vermeiden
    cursor = None

    print(f"Suche nach Posts mit '{TARGET_URL}' seit {since_date}...")

    # 1. Posts durchsuchen (inkl. Paginierung)
    while True:
        params = {
            "q": TARGET_URL,
            "since": since_date,
            "limit": 100,
            "cursor": cursor
        }
        response = client.app.bsky.feed.search_posts(params=params)

        for post in response.posts:
            author = post.author
            # Optional: Prüfen, ob der Link wirklich im Text oder Embed vorkommt,
            # falls die Suche auch unscharfe Treffer liefert
            found_users[author.did] = author.handle

        cursor = response.cursor
        if not cursor:
            break

    print(f"{len(found_users)} eindeutige Accounts gefunden.")

    if not found_users:
        return

    # 2. Bestehende Mitglieder der Liste abrufen (verhindert doppelte Einträge)
    existing_dids = set()
    list_cursor = None
    while True:
        list_resp = client.app.bsky.graph.get_list(
            params={"list": MOD_LIST_URI, "limit": 100, "cursor": list_cursor}
        )
        for item in list_resp.items:
            existing_dids.add(item.subject.did)
        
        list_cursor = list_resp.cursor
        if not list_cursor:
            break

    # 3. Neue Accounts zur Moderationsliste hinzufügen
    added_count = 0
    for did, handle in found_users.items():
        if did in existing_dids:
            print(f"Überspringe {handle} (bereits auf der Liste)")
            continue

        try:
            record = models.AppBskyGraphListitem.Record(
                subject=did,
                list=MOD_LIST_URI,
                created_at=client.get_current_time_iso()
            )
            client.app.bsky.graph.listitem.create(
                repo=client.me.did,
                record=record
            )
            print(f"Hinzugefügt: {handle} ({did})")
            added_count += 1
        except Exception as e:
            print(f"Fehler bei {handle}: {e}")

    print(f"Fertig! {added_count} neue Accounts zur Liste hinzugefügt.")

if __name__ == "__main__":
    main()


