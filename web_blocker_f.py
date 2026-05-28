import os
import subprocess
import shutil
import time


class WebBlocker:
    def __init__(self, blocked_sites):
        self._blocked_sites = blocked_sites
        self._hosts_path = r"C:\Windows\System32\drivers\etc\hosts"
        self._backup_path = r"C:\Windows\System32\drivers\etc\hosts_backup"
        self.redirect_ip = "127.0.0.1"
        self.show_prints = True
        self.create_backup()
        self.state = "Off"

    def flush_dns(self):
        ip_flusher = subprocess.run(
            ["ipconfig", "/flushdns"],
            capture_output=True,
            text=False,
            shell=True
        )
        print(ip_flusher.stdout.decode("utf-8"))
        print(ip_flusher.stderr.decode("utf-8"))

    def create_backup(self):
        if not os.path.exists(self._backup_path):
            shutil.copy(self._hosts_path, self._backup_path)
            if self.show_prints:
                print("Backup created successfully.")
        else:
            if self.show_prints:
                print("Backup already exists.")

    def restore_backup(self):
        if os.path.exists(self._backup_path):
            shutil.copy(self._backup_path, self._hosts_path)
            if self.show_prints:
                print("Backup restored successfully.")
        else:
            if self.show_prints:
                print("No backup found to restore.")

    def block_websites(self):
        with open(self._hosts_path, "r+") as file:
            content = file.read()
            for site in self._blocked_sites:
                if site not in content:
                    file.write(self.redirect_ip + " " + site + "\n")

        if self.show_prints:
            print("Websites blocked successfully.")
        self.flush_dns()

    def unblock_websites(self):
        try:
            with open(self._hosts_path, "r") as file:
                lines = file.readlines()
            with open(self._hosts_path, "w") as file:
                for line in lines:
                    if not any(site in line for site in self._blocked_sites):
                        file.write(line)

            if self.show_prints:
                print("Websites unblocked successfully.")
        except Exception as e:
            if self.show_prints:
                print(f"An error occurred while unblocking websites: {e}\n")
                print("Restoring backup to ensure system stability.")
                self.restore_backup()
        self.flush_dns()

    def add_blocked_site(self, site):
        if site not in self._blocked_sites:
            format1 = site if site.startswith("www.") else "www." + site
            format2 = site if not site.startswith("www.") else site[4:]
            self._blocked_sites.extend([format1, format2])
            self._blocked_sites = list(set(self._blocked_sites))
            if self.state == "On":
                self.block_websites()

            if self.show_prints:
                print(f"{site} added to blocked sites.")
        else:
            if self.show_prints:
                print(f"{site} is already in the blocked sites list.")

    def remove_blocked_site(self, site):
        format1 = site if site.startswith("www.") else "www." + site
        format2 = site if not site.startswith("www.") else site[4:]

        sites_to_remove = [format1, format2]
        for site_format in sites_to_remove:
            if site_format in self._blocked_sites:
                self._blocked_sites.remove(site_format)

        if self.state == "On":
            try:
                with open(self._hosts_path, "r") as file:
                    lines = file.readlines()
                with open(self._hosts_path, "w") as file:
                    for line in lines:
                        if not any(site_format in line for site_format in sites_to_remove):
                            file.write(line)

                if self.show_prints:
                    print(f"{site} removed from blocked sites and hosts file.")
            except Exception as e:
                if self.show_prints:
                    print(f"An error occurred while removing {site} from hosts file: {e}")
                    print("Restoring backup to ensure system stability.")
                    self.restore_backup()
        else:
            if self.show_prints:
                print(f"{site} removed from blocked sites list.")

        self.flush_dns()

    def test_menu(self):
        while True:
            try:
                print("\nBlocked Sites:")
                for site in self._blocked_sites:
                    print(f"- {site}")
                print("\nOptions:")
                print("1. Add a blocked site")
                print(f"2. Toggle block/unblock all sites | {self.state}")
                print("3. Exit")
                print("4. Remove a blocked site")
                choice = input("\nEnter your choice: ")

                match choice:
                    case "1":
                        new_site = input("Enter the website to block (e.g., example.com): ")
                        self.add_blocked_site(new_site)
                    case "2":
                        if self.state == "Off":
                            self.block_websites()
                            self.state = "On"
                        else:
                            self.unblock_websites()
                            self.state = "Off"
                    case "3":
                        print("Exiting the program.")
                        break
                    case "4":
                        site_to_remove = input("Enter the website to unblock (e.g., example.com): ")
                        self.remove_blocked_site(site_to_remove)
                    case _:
                        print("Invalid choice. Please try again.")
            except KeyboardInterrupt:
                print("\nExiting the program. Keyboard interrupt\n")
                self.unblock_websites()
                self.flush_dns()
                break


if __name__ == "__main__":
    blocked_sites = [
        "www.facebook.com",
        "facebook.com",
        "www.youtube.com",
        "youtube.com",
    ]
    blocker = WebBlocker(blocked_sites)
    blocker.test_menu()
