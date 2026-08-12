import time
import requests

def get_headers(token):
    return {
        "Authorization": token,
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
    }

def fetch_guilds(token):
    url = "https://discord.com/api/v9/users/@me/guilds"
    res = requests.get(url, headers=get_headers(token))
    if res.status_code == 200:
        return res.json()
    else:
        print(f"Failed to fetch servers. Response code: {res.status_code}")
        return []

def leave_guild(token, guild_id):
    url = f"https://discord.com/api/v9/users/@me/guilds/{guild_id}"
    res = requests.delete(url, headers=get_headers(token), json={"lurking": False})
    return res.status_code, res.text

def main():
    print("Discord Server Leave Script")
    token = input("Enter your Discord token: ").strip()
    
    whitelist = set()

    while True:
        guilds = fetch_guilds(token)
        print(f"\nYou are currently in {len(guilds)} servers.")
        print(f"Whitelisted servers count: {len(whitelist)}")
        print("\nMenu Options:")
        print("1. View current server count and list names")
        print("2. Leave ALL non-whitelisted servers")
        print("3. Whitelist server IDs (paste as many as you want)")
        print("4. Exit")
        
        choice = input("\nSelect option (1-4): ").strip()
        
        if choice == "1":
            print(f"\nTotal Servers: {len(guilds)}")
            for g in guilds:
                is_owner = " (Owner)" if g.get("owner", False) else ""
                is_whitelisted = " [WHITELISTED]" if g["id"] in whitelist else ""
                print(f"- {g['name']} (ID: {g['id']}){is_owner}{is_whitelisted}")
                
        elif choice == "2":
            if not guilds:
                print("No servers found.")
                continue
            
            targets = [g for g in guilds if g["id"] not in whitelist]
            print(f"\nFound {len(targets)} servers to process (skipping {len(whitelist)} whitelisted).")
            confirm = input("Type YES to confirm leaving these servers: ").strip()
            
            if confirm == "YES":
                for g in targets:
                    if g.get("owner", False):
                        print(f"Skipped: {g['name']} ({g['id']}) - You own this server.")
                        continue

                    status, body = leave_guild(token, g["id"])
                    if status in (200, 204):
                        print(f"Successfully left: {g['name']} ({g['id']})")
                    else:
                        print(f"Failed leaving: {g['name']} ({g['id']}) - HTTP {status}: {body}")
                    
                    time.sleep(2)
                print("Finished processing servers.")
            else:
                print("Action cancelled.")
                
        elif choice == "3":
            raw_input = input("Enter guild IDs separated by commas or spaces: ")
            ids = [item.strip() for item in raw_input.replace(",", " ").split() if item.strip()]
            for gid in ids:
                whitelist.add(gid)
                print(f"Added to whitelist: {gid}")
            print(f"Updated whitelist count: {len(whitelist)}")
            
        elif choice == "4":
            print("Exiting.")
            break
        else:
            print("Invalid choice.")

if __name__ == "__main__":
    main()
