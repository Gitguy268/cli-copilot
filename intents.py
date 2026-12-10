"""Intent bank for build_dataset.py.

Each intent: tool, category, command template, English phrasings, Dutch phrasings.
Slots are {name}; a slot named like a pool (dir, dir2, file...) draws from that pool. Phrasings are split by " | ".
Canonical command form: long flags, except where the short form is the idiom (tar -czf, rg -i, fd -e,
git -m/-n, container -it/-v/-p/-e) or the tool only has the short form (text -f/-o/-p/-l).
"""

POOLS = {
    # the last quarter of each pool is held out for the test split
    "dir": ["~/Photos", "~/Documents", "~/Music", "~/projects/site", "~/Desktop/scans", "./src", "~/notes",
            "~/Downloads/raw", "~/code/api", "~/Videos/2025", "./build", "~/backups/db", "~/Pictures/2023",
            "~/work/reports", "./assets", "~/thesis"],
    "dir2": ["~/restored", "/tmp/out", "~/Desktop/export", "./dist", "~/archive", "/tmp/restore-test",
             "~/vault-copy", "./unpacked", "~/Desktop/recovered", "/tmp/check"],
    "path": ["~/Photos/2024", "~/Documents/taxes", "~/notes/journal.md", "~/projects/site/index.html",
             "~/Music/live", "~/Documents/contracts", "~/thesis/draft.docx", "~/Pictures/holiday"],
    "remote": ["b2:photos", "gdrive:backup", "s3:my-bucket/archive", "dropbox:Music", "onedrive:Work",
               "b2:offsite/docs", "gdrive:projects", "s3:media-store/raw", "sftp:nas/backup", "pcloud:videos"],
    "rname": ["b2", "gdrive", "s3backup", "offsite", "nas", "wasabi"],
    "rclone_remote": ["b2:my-bucket/skyhold", "gdrive:skyhold", "s3:vault-bucket", "onedrive:Vault", "wasabi:cold"],
    "video": ["talk.mp4", "interview.mov", "clip.mkv", "screen-recording.mov", "lecture.webm", "drone.mp4",
              "trailer.mov", "demo.mkv"],
    "audio": ["podcast.wav", "song.flac", "voice-memo.m4a", "mixdown.wav", "set.aiff", "interview.wav"],
    "archive_name": ["backup", "site", "photos-2024", "project", "logs", "release", "thesis", "dotfiles"],
    "archive": ["backup.7z", "site.zip", "photos.tar.gz", "release.tar.xz", "logs.zip", "old-mail.7z",
                "dataset.tar.zst", "invoices.zip"],
    "tarball": ["site.tar.gz", "backup.tar.gz", "logs.tar.gz", "src.tar.gz", "photos.tar.gz", "release.tar.gz"],
    "ext": ["py", "md", "go", "ts", "js", "json", "yaml", "rs", "swift", "toml", "css", "sh"],
    "pattern": ["TODO", "FIXME", "api_key", "deprecated", "console.log", "panic", "localhost", "XXX",
                "password", "unwrap"],
    "phrase": ["func main", "import React", "use strict", "def test", "Not implemented", "BEGIN RSA"],
    "artist": ["Nujabes", "Bonobo", "Miles Davis", "Daft Punk", "Khruangbin", "Bicep", "Kendrick Lamar",
               "Fred again", "Nina Simone", "Floating Points"],
    "album": ["Modal Soul", "Kind of Blue", "Discovery", "Migration", "Isles", "Blue Train"],
    "genre": ["Jazz", "Hip-Hop", "Electronic", "Ambient", "Soul", "House", "Classical"],
    "music_dir": ["~/Music", "~/Music/vinyl-rips", "/Volumes/Media/Music", "~/Downloads/albums", "~/Music/flac"],
    "image": ["alpine", "ubuntu:24.04", "python:3.12-slim", "node:22", "debian:trixie", "nginx:latest",
              "golang:1.25", "postgres:17", "redis:8", "fedora:42"],
    "cname": ["web", "db", "api", "worker", "devbox", "cache", "builder", "scratch"],
    "port": ["8080", "3000", "5432", "8000", "9090", "4000"],
    "cpus": ["2", "4", "6", "8"],
    "mem": ["2G", "4G", "8G", "512M", "1G", "6G"],
    "branch": ["main", "feature/login", "fix/upload-timeout", "dev", "release/2.1", "docs/readme",
               "refactor/api", "hotfix/crash"],
    "n": ["5", "10", "20", "3", "50", "15"],
    "num": ["2", "3", "4", "7"],
    "commit_msg": ["Fix login redirect", "Add upload progress bar", "Update README", "Bump version to 1.2.0",
                   "Remove dead code", "Handle empty playlists", "Tidy imports", "Speed up search"],
    "author": ["alice", "bob", "Lucas", "sam", "dependabot"],
    "since": ["2 weeks ago", "yesterday", "3 days ago", "last monday", "1 month ago"],
    "age": ["7d", "30d", "24h", "90d", "1y"],
    "size": ["100M", "1G", "50M", "500M"],
    "bw": ["10M", "2M", "5M", "20M"],
    "transfers": ["8", "16", "4", "32"],
    "time": ["00:01:30", "00:00:10", "00:12:00", "01:02:03", "00:05:00"],
    "dur": ["30", "10", "60", "15", "45"],
    "crf": ["23", "28", "18", "20", "26"],
    "width": ["1280", "720", "1920", "640", "480"],
    "fps": ["30", "24", "60", "15", "12"],
    "abr": ["128k", "192k", "320k", "96k"],
    "rate": ["44100", "48000", "16000", "22050"],
    "level": ["9", "5", "1", "7", "3"],
    "split": ["100m", "700m", "4095m", "2g", "250m"],
    "pw_env": ["$VAULT_PASS", "$SKYHOLD_PW", "$BACKUP_PASSWORD"],
    "keyfile": ["~/.age/key.txt", "~/keys/backup.age", "~/.config/age/me.txt"],
    "recipient": ["age1ql3z7hjy54pw3hyww5ayyfg7zqgvc7w3j2elw8zmrj2kg5sfn9aqmcac8p", "~/.age/team.pub",
                  "~/keys/recipients.txt"],
    "note": ["buy oat milk", "call the dentist on friday", "idea: dark mode for the shelf app",
             "renew passport before june", "ask Sam about the deploy", "book train to Utrecht"],
    "query": ["meeting", "groceries", "ideas", "deploy", "recipes", "travel"],
    "notetitle": ["Shopping list", "Weekly review", "Ideas", "Meeting notes", "Reading list"],
    "vault": ["~/Obsidian/Main", "~/Documents/Vault", "~/Notes/obsidian"],
    "graph": ["~/Logseq/graph", "~/Documents/logseq"],
    "interval": ["30s", "1m", "5m", "10s"],
    "fmt": ["html", "txt", "json", "csv", "rtf", "md"],
    "lang": ["nl", "en", "de", "auto"],
    "gguf": ["~/models/whisper-small.gguf", "~/models/stt.gguf", "~/models/ggml-base.bin"],
    "seconds": ["30", "90", "120", "15"],
    "vol": ["40", "60", "25", "80", "100"],
    "idx": ["3", "5", "0", "12", "7"],
    "theme": ["nujabes", "graduation", "default"],
    "fx": ["bass", "vocal", "warm", "loud"],
    "addr": ["127.0.0.1:7480", "127.0.0.1:9000", "0.0.0.0:7480"],
    "ref": ["HEAD~1", "HEAD~3", "v1.2.0", "origin/main"],
    "tag": ["v1.0.0", "v2.3.1", "v0.9.0-rc1", "v1.4.2"],
    "sha": ["a1b2c3d", "9f8e7d6", "4c3b2a1", "e5f6a7b"],
    "file": ["main.go", "README.md", "src/app.ts", "config.yaml", "server.py", "Makefile"],
    "range": ["10,40", "1,25", "100,140"],
    "vname": ["pgdata", "cache", "models", "shared"],
    "netname": ["backend", "lab", "frontend"],
    "depth": ["1", "2", "3"],
    "glob": ["*.min.js", "*.lock", "dist/**", "*.snap"],
    "strip": ["1", "2"],
    "limit": ["10", "25", "50", "5"],
    "stem": ["out", "final", "web", "clip", "export", "small", "share", "tools"],
    # (command value, words people use): rg's type names and fd extensions shown as language names
    "rgtype": [("py", "Python"), ("go", "Go"), ("ts", "TypeScript"), ("js", "JavaScript"), ("rust", "Rust"),
               ("markdown", "Markdown"), ("json", "JSON"), ("yaml", "YAML"), ("cpp", "C++"), ("java", "Java"),
               ("ruby", "Ruby"), ("swift", "Swift"), ("toml", "TOML"), ("css", "CSS"), ("sh", "shell")],
    "langext": [("py", "Python"), ("go", "Go"), ("ts", "TypeScript"), ("js", "JavaScript"), ("rs", "Rust"),
                ("md", "Markdown"), ("json", "JSON"), ("yaml", "YAML"), ("java", "Java"), ("rb", "Ruby"),
                ("swift", "Swift"), ("sh", "shell script"), ("toml", "TOML"), ("css", "CSS"), ("kt", "Kotlin")],
}
I = []


def intent(tool, cat, cmd, en, nl=""):
    I.append({"tool": tool, "cat": cat, "cmd": cmd,
              "en": [p.strip() for p in en.split(" | ") if p.strip()],
              "nl": [p.strip() for p in nl.split(" | ") if p.strip()]})


# ---------------------------------------------------------------- skyhold (encrypted vault backup)
intent("skyhold", "single", "skyhold init",
       "set up a new skyhold vault | initialize skyhold | create my encrypted skyhold vault for the first time",
       "zet een nieuwe skyhold-kluis op | initialiseer skyhold")
intent("skyhold", "single", "skyhold init --encrypt-cloud=false",
       "set up skyhold without encrypting names in the cloud | initialize skyhold but leave cloud names and contents unencrypted by a cloud key",
       "zet skyhold op zonder cloudversleuteling")
intent("skyhold", "single", "skyhold remote add {rname} {rclone_remote}",
       "add a skyhold remote called {rname} pointing at {rclone_remote} | register {rclone_remote} as skyhold remote {rname} | connect skyhold to the rclone remote {rclone_remote} under the name {rname}",
       "voeg een skyhold-remote {rname} toe die naar {rclone_remote} wijst | koppel {rclone_remote} aan skyhold als {rname}")
intent("skyhold", "single", "skyhold remote list",
       "which cloud remotes does skyhold use | list my skyhold remotes | show the remotes configured in skyhold",
       "welke remotes gebruikt skyhold | toon mijn skyhold-remotes")
intent("skyhold", "single", "skyhold remote rm {rname}",
       "remove the skyhold remote {rname} | stop using {rname} as a skyhold remote | delete remote {rname} from skyhold",
       "verwijder de skyhold-remote {rname}")
intent("skyhold", "single", "skyhold remote config",
       "open the rclone remote setup from skyhold | configure cloud remotes through skyhold",
       "open de remote-configuratie van skyhold")
intent("skyhold", "single", "skyhold add {dir}",
       "add {dir} to my skyhold vault | stage {dir} for the encrypted backup | put {dir} in skyhold | stage {dir} in skyhold without uploading yet",
       "voeg {dir} toe aan mijn skyhold-kluis | zet {dir} klaar voor de versleutelde back-up")
intent("skyhold", "pipeline", "skyhold add {dir} && skyhold push",
       "back up {dir} to my skyhold vault | back up {dir} with skyhold | put {dir} in my encrypted vault and upload it | stage {dir} and push the vault to the cloud",
       "maak een back-up van {dir} in mijn skyhold-kluis | zet {dir} in de kluis en upload hem")
intent("skyhold", "single", "skyhold add {dir} {path}",
       "stage both {dir} and {path} in skyhold | add {dir} and {path} to the vault",
       "voeg {dir} en {path} toe aan skyhold")
intent("skyhold", "single", "skyhold forget {path}",
       "stop backing up {path} in skyhold | remove {path} from the skyhold vault list | make skyhold forget {path}",
       "laat skyhold {path} vergeten | haal {path} uit de skyhold-back-up")
intent("skyhold", "single", "skyhold push",
       "upload my skyhold vault to the cloud | push the encrypted vault | sync staged skyhold files to the remotes",
       "upload mijn skyhold-kluis naar de cloud | push de kluis")
intent("skyhold", "safe", "skyhold verify",
       "check that my skyhold backup in the cloud is intact | verify the skyhold vault | make sure the uploaded vault matches",
       "controleer of mijn skyhold-back-up klopt | verifieer de kluis")
intent("skyhold", "safe", "skyhold status --json",
       "show skyhold status as JSON | what is staged in skyhold, in JSON | machine-readable skyhold status",
       "toon de skyhold-status als JSON | geef skyhold-status in JSON")
intent("skyhold", "safe", "skyhold status",
       "what is the state of my skyhold vault | show skyhold status | is skyhold set up and what is staged",
       "wat is de status van skyhold | toon skyhold-status")
intent("skyhold", "single", "skyhold restore {path} --to {dir2}",
       "restore {path} from skyhold into {dir2} | get {path} back from the vault and put it in {dir2} | recover {path} from my skyhold backup to {dir2} without touching the original",
       "zet {path} uit skyhold terug in {dir2} | herstel {path} uit de kluis naar {dir2}")
intent("skyhold", "single", "skyhold restore {path} --overwrite",
       "restore {path} from skyhold over the existing files | bring back {path} from the vault and overwrite what is there",
       "herstel {path} uit skyhold en overschrijf de bestaande bestanden")
intent("skyhold", "single", "skyhold restore --to {dir2}",
       "restore everything from the skyhold vault into {dir2} | restore all skyhold files to {dir2}",
       "herstel alles uit skyhold naar {dir2}")
intent("skyhold", "single", "skyhold recover --remote {rclone_remote} --to {dir2}",
       "recover a skyhold vault from {rclone_remote} into {dir2} on a new machine | rebuild my vault from {rclone_remote} into {dir2}",
       "haal een skyhold-kluis terug van {rclone_remote} naar {dir2} op een nieuwe computer")
intent("skyhold", "single", "skyhold recover --remote {rclone_remote} --to {dir2} --no-encryption",
       "recover the unencrypted skyhold vault at {rclone_remote} into {dir2} | recover from {rclone_remote} to {dir2}, the cloud copy has no encryption",
       "herstel de onversleutelde kluis van {rclone_remote} naar {dir2}")
intent("skyhold", "single", "skyhold cloud-key",
       "show my skyhold cloud key | print the cloud key so I can store it safely",
       "toon mijn skyhold-cloudsleutel")
intent("skyhold", "single", "skyhold passwd",
       "change my skyhold password | set a new vault password in skyhold",
       "wijzig mijn skyhold-wachtwoord")
intent("skyhold", "single", "skyhold serve --addr {addr} --open",
       "start the skyhold web UI on {addr} and open it in the browser | run skyhold serve at {addr} and open the page",
       "start de skyhold-webinterface op {addr} en open hem")
intent("skyhold", "single", "skyhold serve",
       "start the skyhold web interface | run the skyhold web UI",
       "start de skyhold-webinterface")
intent("skyhold", "single", "skyhold release",
       "free disk space by releasing the files skyhold has safely backed up | release backed-up originals in skyhold",
       "maak ruimte vrij door skyhold de geback-upte originelen te laten loslaten")
intent("skyhold", "pipeline", "skyhold add {dir} && skyhold push && skyhold verify",
       "add {dir} to skyhold, upload it and then verify the backup | back up {dir} to the vault end to end: stage, push, verify | stage {dir}, push the vault, then check it",
       "voeg {dir} toe aan skyhold, upload en controleer daarna de back-up | maak een volledige skyhold-back-up van {dir}: toevoegen, pushen, verifiëren")
intent("skyhold", "pipeline", "skyhold status --json | jq -r '.entries[].original'",
       "list the original paths of everything in skyhold | print every file skyhold tracks, one per line, from the JSON status",
       "toon de originele paden van alles in skyhold")
intent("skyhold", "pipeline", "skyhold status --json | jq -r '.remotes[].name'",
       "print just the names of my skyhold remotes from the JSON status | give me only the skyhold remote names",
       "geef alleen de namen van mijn skyhold-remotes")
intent("skyhold", "pipeline", "printf '%s\\n' \"{pw_env}\" | skyhold push --password-stdin",
       "push the skyhold vault non-interactively with the password from {pw_env} | upload the vault in a script, feeding the password from {pw_env} on stdin",
       "push de skyhold-kluis zonder vragen, met het wachtwoord uit {pw_env}")
intent("skyhold", "pipeline", "printf '%s\\n' \"{pw_env}\" | skyhold verify --password-stdin",
       "verify the vault from a script using the password in {pw_env} | run skyhold verify with the password piped from {pw_env}",
       "verifieer de kluis in een script met het wachtwoord uit {pw_env}")
intent("skyhold", "pipeline", "skyhold verify && skyhold restore {path} --to {dir2}",
       "verify the vault first, then restore {path} into {dir2} | check the backup and if it is fine restore {path} to {dir2}",
       "controleer eerst de kluis en herstel dan {path} naar {dir2}")

# ---------------------------------------------------------------- needle (music player)
intent("needle", "single", "needle play {music_dir}",
       "play the music in {music_dir} with needle | start needle on {music_dir} inline | play {music_dir} in the terminal",
       "speel de muziek in {music_dir} af met needle | speel {music_dir} in de terminal")
intent("needle", "single", "needle play --shuffle --volume {vol} {music_dir}",
       "shuffle {music_dir} at volume {vol} with needle | play {music_dir} shuffled, volume {vol} | needle: random order, volume {vol}, folder {music_dir}",
       "speel {music_dir} in willekeurige volgorde op volume {vol} | shuffle {music_dir} op volume {vol}")
intent("needle", "single", "needle play --repeat one {audio}",
       "play {audio} on repeat | loop {audio} forever in needle | play {audio} and repeat the one track",
       "speel {audio} herhaald af | laat {audio} steeds opnieuw spelen")
intent("needle", "single", "needle play --repeat all {music_dir}",
       "play {music_dir} and repeat the whole queue | loop all of {music_dir}",
       "speel {music_dir} en herhaal de hele wachtrij")
intent("needle", "single", "needle play --fx {fx} {music_dir}",
       "play {music_dir} with the {fx} effect | needle with {fx} fx on {music_dir}",
       "speel {music_dir} met het {fx}-effect")
intent("needle", "single", "needle play --tui {music_dir}",
       "open {music_dir} in needle's full-screen player | play {music_dir} in the full TUI",
       "open {music_dir} in de volledige needle-TUI")
intent("needle", "single", "needle --theme {theme} {music_dir}",
       "open needle full screen on {music_dir} with the {theme} theme | start the needle TUI with theme {theme} for {music_dir}",
       "open needle op volledig scherm met thema {theme} voor {music_dir}")
intent("needle", "single", "needle",
       "open my music library in needle | start the needle TUI with my indexed library",
       "open mijn muziekbibliotheek in needle")
intent("needle", "single", "needle daemon --background {music_dir}",
       "play {music_dir} in the background with no UI | start a needle daemon playing {music_dir} detached | background music from {music_dir}",
       "speel {music_dir} op de achtergrond zonder interface | start een needle-daemon met {music_dir}")
intent("needle", "single", "needle daemon --background --shuffle {music_dir}",
       "start needle in the background shuffling {music_dir} | detached daemon, shuffle on, folder {music_dir}",
       "start needle op de achtergrond en shuffle {music_dir}")
intent("needle", "single", "needle index {music_dir}",
       "scan {music_dir} into needle's library | index my music in {music_dir} | add {music_dir} to the needle library index",
       "scan {music_dir} in de needle-bibliotheek | indexeer de muziek in {music_dir}")
intent("needle", "single", "needle list --artist '{artist}'",
       "list my tracks by {artist} | which songs by {artist} are in my library | show needle tracks from {artist}",
       "toon mijn nummers van {artist} | welke nummers van {artist} heb ik")
intent("needle", "single", "needle list --artist '{artist}' --json",
       "list {artist} tracks from the needle library as JSON | give me {artist}'s songs in JSON",
       "geef de nummers van {artist} als JSON")
intent("needle", "single", "needle list --album '{album}'",
       "show the tracks of the album {album} | list {album} in my library",
       "toon de nummers van het album {album}")
intent("needle", "single", "needle list --genre {genre} --limit {limit}",
       "show at most {limit} {genre} tracks | list {limit} songs in the {genre} genre",
       "toon maximaal {limit} {genre}-nummers")
intent("needle", "single", "needle list --search '{query}'",
       "search my music library for {query} | find tracks matching {query} in needle",
       "zoek in mijn muziekbibliotheek naar {query}")
intent("needle", "single", "needle list --group artists",
       "list all artists in my library | which artists do I have in needle | group the library by artist",
       "toon alle artiesten in mijn bibliotheek | welke artiesten heb ik")
intent("needle", "single", "needle list --group albums --json",
       "list my albums as JSON | all albums in the needle library in JSON",
       "geef al mijn albums als JSON")
intent("needle", "single", "needle list --group genres",
       "which genres are in my music library | list genres in needle",
       "welke genres staan er in mijn bibliotheek")
intent("needle", "single", "needle list --artist '{artist}' --paths",
       "print only the file paths of my {artist} songs | give me the files for {artist}, paths only",
       "geef alleen de bestandspaden van mijn {artist}-nummers")
intent("needle", "single", "needle art --rows {limit} {audio}",
       "show the cover art of {audio} at {limit} rows | print the album art for {audio}, {limit} rows tall",
       "toon de hoes van {audio} op {limit} regels")
intent("needle", "single", "needle toggle",
       "pause or resume the music | toggle playback in needle | play/pause",
       "pauzeer of hervat de muziek | play/pauze")
intent("needle", "single", "needle pause",
       "pause the music | pause needle",
       "pauzeer de muziek")
intent("needle", "single", "needle resume",
       "resume the music | continue playing in needle",
       "hervat de muziek")
intent("needle", "single", "needle next",
       "skip this song | next track | play the next track in needle",
       "volgend nummer | sla dit nummer over")
intent("needle", "single", "needle prev",
       "go back a track | previous song | play the previous track",
       "vorig nummer | ga een nummer terug")
intent("needle", "single", "needle stop",
       "stop playback | stop the music in needle",
       "stop het afspelen")
intent("needle", "single", "needle seek {seconds}",
       "jump to {seconds} seconds in the current track | seek to second {seconds}",
       "spring naar seconde {seconds} in het huidige nummer")
intent("needle", "single", "needle seek +{seconds}",
       "skip ahead {seconds} seconds | fast forward {seconds} seconds",
       "spoel {seconds} seconden vooruit")
intent("needle", "single", "needle vol {vol}",
       "set the volume to {vol} | needle volume {vol} | make the music volume {vol}",
       "zet het volume op {vol}")
intent("needle", "single", "needle vol +10",
       "turn the music up a bit | raise the volume by 10",
       "zet de muziek wat harder | volume 10 omhoog")
intent("needle", "single", "needle shuffle on",
       "turn shuffle on | shuffle the current queue",
       "zet shuffle aan")
intent("needle", "single", "needle shuffle off",
       "turn shuffle off | play the queue in order again",
       "zet shuffle uit")
intent("needle", "single", "needle repeat one",
       "repeat the current song | set repeat to one track",
       "herhaal het huidige nummer")
intent("needle", "single", "needle add {music_dir}",
       "add {music_dir} to the queue | queue up {music_dir} in the running player",
       "voeg {music_dir} toe aan de wachtrij")
intent("needle", "single", "needle clear",
       "clear the play queue | empty needle's queue",
       "leeg de wachtrij")
intent("needle", "single", "needle jump {idx}",
       "jump to track {idx} in the queue | play queue position {idx}",
       "spring naar nummer {idx} in de wachtrij")
intent("needle", "single", "needle remove {idx}",
       "remove item {idx} from the queue | take track {idx} out of the queue",
       "haal nummer {idx} uit de wachtrij")
intent("needle", "safe", "needle status --json",
       "what is playing right now, as JSON | needle status in JSON",
       "wat speelt er nu, in JSON")
intent("needle", "safe", "needle status",
       "what song is playing | show the player status",
       "welk nummer speelt er")
intent("needle", "safe", "needle queue --json",
       "show the queue as JSON | print needle's queue in JSON",
       "toon de wachtrij als JSON")
intent("needle", "single", "needle quit",
       "quit the needle daemon | stop the background player completely",
       "sluit de needle-daemon af")
intent("needle", "pipeline", "needle status --json | jq -r '.state.track.title'",
       "print just the title of the current song | what is the name of the track playing, title only",
       "geef alleen de titel van het huidige nummer")
intent("needle", "pipeline", "needle watch --json | jq -r 'select(.event==\"track\") | .state.track.title'",
       "print each new song title as tracks change | follow the player and output the title every time the track changes",
       "toon elke nieuwe titel wanneer het nummer wisselt")
intent("needle", "pipeline", "needle --raw {audio} | jq -r 'select(.event==\"track\") | .state.track.title'",
       "play {audio} and print the track title from the JSON events | raw-play {audio} and pull the title out of the event stream",
       "speel {audio} af en haal de titel uit de JSON-events")
intent("needle", "pipeline", "printf '%s\\n' '{{\"cmd\":\"load\",\"paths\":[\"{audio}\"]}}' '{{\"cmd\":\"seek\",\"value\":{seconds}}}' | needle --headless",
       "drive needle headless: load {audio} and seek to {seconds} seconds | script needle over JSON lines to load {audio} then seek to {seconds}",
       "stuur needle headless aan: laad {audio} en spring naar {seconds} seconden")
intent("needle", "pipeline", "needle list --artist '{artist}' --paths | head -n {limit}",
       "the first {limit} file paths of my {artist} tracks | show only {limit} paths for {artist}",
       "de eerste {limit} bestandspaden van {artist}")
intent("needle", "pipeline", "needle list --genre {genre} --json | jq -r '.[].path'",
       "print the paths of all {genre} tracks from the JSON listing | list {genre} files via JSON and keep only the path",
       "geef de paden van alle {genre}-nummers via JSON")
intent("needle", "pipeline", "needle list --artist '{artist}' --paths | xargs needle add",
       "queue every {artist} track in the running player | add all my {artist} songs to the queue",
       "zet alle nummers van {artist} in de wachtrij")
intent("needle", "pipeline", "needle index {music_dir} && needle list --group artists",
       "index {music_dir} and then list the artists | scan {music_dir} and show which artists it found",
       "indexeer {music_dir} en toon daarna de artiesten")

# ---------------------------------------------------------------- container (Apple container fork)
intent("container", "single", "container here {image} bash",
       "open a bash shell in a throwaway {image} VM right in this terminal | give me a {image} shell here, no system service | run {image} inside this terminal with bash",
       "open een bash-shell in een tijdelijke {image}-VM in deze terminal | geef me hier een {image}-shell")
intent("container", "single", "container here -c {cpus} -m {mem} {image} sh",
       "run {image} in this terminal with {cpus} CPUs and {mem} memory, shell sh | here VM: {image}, {cpus} cpus, {mem} RAM",
       "draai {image} in deze terminal met {cpus} CPU's en {mem} geheugen")
intent("container", "single", "container here -v {dir}:/work -w /work {image} sh",
       "mount {dir} at /work in a {image} VM in this terminal and start there | open {image} here with {dir} mounted as /work as the working dir",
       "koppel {dir} aan /work in een {image}-VM hier en begin daar")
intent("container", "single", "container here -e DEBUG=1 --name {cname} {image}",
       "start a here VM named {cname} from {image} with DEBUG=1 | run {image} in the terminal, name {cname}, env DEBUG=1",
       "start een here-VM {cname} van {image} met DEBUG=1")
intent("container", "single", "container dash",
       "open the container dashboard | show a live dashboard of containers and images | container TUI overview",
       "open het container-dashboard")
intent("container", "single", "container dash --interval {num}",
       "open the container dashboard refreshing every {num} seconds | live container overview, refresh every {num}s",
       "open het dashboard met verversen elke {num} seconden")
intent("container", "single", "container run --rm -it {image} sh",
       "run an interactive {image} container that is removed afterwards | start a temporary {image} container with a shell",
       "start een tijdelijke interactieve {image}-container met een shell")
intent("container", "single", "container run -d --name {cname} -p {port}:{port} {image}",
       "run {image} in the background as {cname} and publish port {port} | start a detached container {cname} from {image} with port {port} open",
       "start {image} op de achtergrond als {cname} met poort {port}")
intent("container", "single", "container run --rm -v {dir}:/src -w /src {image} ls",
       "list /src in a {image} container with {dir} mounted there | mount {dir} into a throwaway {image} container and run ls in it",
       "koppel {dir} in een tijdelijke {image}-container en voer ls uit")
intent("container", "single", "container run -d --name {cname} -m {mem} -c {cpus} {image}",
       "start {cname} from {image} in the background with {mem} memory and {cpus} CPUs | detached {image} container {cname}, limit {mem} RAM and {cpus} cpus",
       "start {cname} van {image} op de achtergrond met {mem} geheugen en {cpus} CPU's")
intent("container", "single", "container run --rm -e PORT={port} {image}",
       "run {image} once with PORT set to {port} | throwaway {image} container with env PORT={port}",
       "draai {image} eenmalig met PORT={port}")
intent("container", "single", "container exec -it {cname} sh",
       "open a shell inside the running container {cname} | exec into {cname}",
       "open een shell in de draaiende container {cname}")
intent("container", "safe", "container list --all",
       "list all containers, also stopped ones | show every container including stopped",
       "toon alle containers, ook gestopte")
intent("container", "safe", "container list --format json",
       "list running containers as JSON | running containers in JSON format",
       "toon draaiende containers als JSON")
intent("container", "safe", "container list",
       "which containers are running | show running containers",
       "welke containers draaien er")
intent("container", "single", "container stop {cname}",
       "stop the container {cname} | shut down {cname}",
       "stop de container {cname}")
intent("container", "single", "container delete {cname}",
       "delete the container {cname} | remove container {cname}",
       "verwijder de container {cname}")
intent("container", "single", "container logs --follow {cname}",
       "follow the logs of {cname} | tail {cname}'s logs live",
       "volg de logs van {cname}")
intent("container", "single", "container logs -n {limit} {cname}",
       "show the last {limit} log lines of {cname} | last {limit} lines from {cname}'s logs",
       "toon de laatste {limit} logregels van {cname}")
intent("container", "single", "container start {cname}",
       "start the stopped container {cname} again | start {cname}",
       "start de container {cname} weer")
intent("container", "single", "container kill {cname}",
       "kill {cname} immediately | force stop the container {cname}",
       "kill {cname} direct")
intent("container", "safe", "container inspect {cname}",
       "show the details of container {cname} | inspect {cname}",
       "toon de details van container {cname}")
intent("container", "safe", "container stats --format json",
       "resource usage of my containers as JSON | container CPU and memory stats in JSON",
       "resourcegebruik van mijn containers als JSON")
intent("container", "single", "container prune",
       "remove all stopped containers | clean up stopped containers",
       "verwijder alle gestopte containers")
intent("container", "single", "container image pull {image}",
       "pull the image {image} | download {image} for container",
       "haal de image {image} op")
intent("container", "safe", "container image list",
       "list my container images | which images do I have locally",
       "toon mijn container-images")
intent("container", "single", "container image delete {image}",
       "delete the image {image} | remove image {image}",
       "verwijder de image {image}")
intent("container", "single", "container image prune",
       "remove unused images | prune container images",
       "verwijder ongebruikte images")
intent("container", "single", "container image save --output {archive_name}.tar {image}",
       "save the image {image} to {archive_name}.tar | export {image} as a tar file called {archive_name}.tar",
       "sla de image {image} op als {archive_name}.tar")
intent("container", "single", "container system start",
       "start the container system service | start container's API server",
       "start de container-systeemservice")
intent("container", "single", "container system stop",
       "stop the container system service | shut down container's services",
       "stop de container-systeemservice")
intent("container", "safe", "container system status",
       "is the container service running | container system status",
       "draait de container-service")
intent("container", "safe", "container system df",
       "how much disk do containers and images use | container disk usage",
       "hoeveel schijfruimte gebruiken containers en images")
intent("container", "single", "container volume create {vname}",
       "create a volume called {vname} | make a container volume {vname}",
       "maak een volume {vname}")
intent("container", "safe", "container volume list",
       "list container volumes | which volumes exist",
       "toon de container-volumes")
intent("container", "single", "container network create {netname}",
       "create a network named {netname} | make a container network {netname}",
       "maak een netwerk {netname}")
intent("container", "pipeline", "container list --all --quiet | xargs container delete",
       "delete every container, running or stopped | remove all containers by id",
       "verwijder alle containers")
intent("container", "pipeline", "container image pull {image} && container run --rm -it {image} sh",
       "pull {image} and then open a temporary shell in it | download {image} and start an interactive throwaway container",
       "haal {image} op en open er daarna een tijdelijke shell in")

# ---------------------------------------------------------------- text (textarea-cli notes)
intent("text", "single", "text {note}",
       "make a quick note: {note} | jot down \"{note}\" | save a note saying {note}",
       "maak een snelle notitie: {note} | schrijf op: {note}")
intent("text", "safe", "text ls",
       "list my notes | show all my textarea notes",
       "toon mijn notities")
intent("text", "safe", "text ls --json",
       "list my notes as JSON | notes in JSON",
       "geef mijn notities als JSON")
intent("text", "safe", "text ls --json --text",
       "list my notes as JSON including their text | dump all notes with their content as JSON",
       "geef al mijn notities met hun tekst als JSON")
intent("text", "safe", "text ls {query}",
       "search my notes for {query} | find notes about {query}",
       "zoek in mijn notities naar {query}")
intent("text", "safe", "text show '{notetitle}'",
       "show the note {notetitle} | print my {notetitle} note",
       "toon de notitie {notetitle}")
intent("text", "single", "text edit '{notetitle}'",
       "edit the note {notetitle} | open {notetitle} in my editor",
       "bewerk de notitie {notetitle}")
intent("text", "single", "text new",
       "start a new note | create an empty note",
       "begin een nieuwe notitie")
intent("text", "single", "text today",
       "open today's note | today's daily note",
       "open de notitie van vandaag")
intent("text", "safe", "text tasks",
       "list my open tasks | what tasks are left in my notes",
       "toon mijn openstaande taken")
intent("text", "safe", "text tasks --all --json",
       "all tasks including done ones as JSON | every task in my notes, finished too, in JSON",
       "alle taken, ook afgeronde, als JSON")
intent("text", "single", "text export -f {fmt} -o '{notetitle}.{fmt}' '{notetitle}'",
       "export the note {notetitle} as {fmt} to {notetitle}.{fmt} | save {notetitle} as a {fmt} file",
       "exporteer de notitie {notetitle} als {fmt}")
intent("text", "safe", "text sync --dry-run",
       "show what a notes sync would change without changing anything | dry run the textarea sync | preview the note sync",
       "laat zien wat synchroniseren zou veranderen zonder iets te wijzigen | proefrun van de notitiesync")
intent("text", "single", "text sync",
       "sync my notes now | run the textarea sync",
       "synchroniseer mijn notities nu")
intent("text", "single", "text sync --watch {interval}",
       "keep syncing my notes every {interval} | sync notes continuously every {interval}",
       "blijf mijn notities elke {interval} synchroniseren")
intent("text", "single", "text sync --add obsidian --path {vault}",
       "sync my notes with the Obsidian vault at {vault} | add {vault} as an Obsidian sync target",
       "synchroniseer mijn notities met de Obsidian-kluis in {vault}")
intent("text", "single", "text sync --add logseq --path {graph}",
       "add the Logseq graph at {graph} as a sync target | sync notes with Logseq in {graph}",
       "voeg de Logseq-graaf in {graph} toe als synchronisatiedoel")
intent("text", "single", "text sync --add applenotes --folder Textarea",
       "sync my notes two-way with Apple Notes in the Textarea folder | add Apple Notes as a sync target",
       "synchroniseer mijn notities met Apple Notities")
intent("text", "safe", "text sync --list",
       "which sync targets do my notes have | list the note sync targets",
       "welke synchronisatiedoelen hebben mijn notities")
intent("text", "single", "text bridge --port {port}",
       "start the textarea bridge on port {port} | run the localhost notes bridge at port {port}",
       "start de textarea-bridge op poort {port}")
intent("text", "single", "text agent install",
       "install the background sync agent for my notes | sync notes automatically with launchd",
       "installeer de sync-agent voor mijn notities")
intent("text", "safe", "text trash ls",
       "what is in the notes trash | list deleted notes",
       "wat staat er in de prullenbak van mijn notities")
intent("text", "single", "text trash empty",
       "empty the notes trash | permanently delete trashed notes",
       "leeg de prullenbak van mijn notities")
intent("text", "single", "text transcribe --model {gguf} -l {lang} {audio}",
       "transcribe {audio} into a note with the model {gguf}, language {lang} | turn {audio} into text using {gguf} ({lang})",
       "zet {audio} om naar een notitie met model {gguf}, taal {lang}")
intent("text", "single", "text theme --mode dark",
       "switch my notes theme to dark | use dark mode in text",
       "zet het notitiethema op donker")
intent("text", "single", "text link -p {pw_env} '{notetitle}'",
       "make a password protected share link for {notetitle} using {pw_env} | share {notetitle} as an encrypted link, password from {pw_env}",
       "maak een beveiligde deellink voor {notetitle} met het wachtwoord uit {pw_env}")
intent("text", "pipeline", "text ls --json | jq -r '.[].title'",
       "print only the titles of my notes | list note titles, one per line",
       "geef alleen de titels van mijn notities")
intent("text", "pipeline", "text sync --dry-run && text sync",
       "preview the note sync and then actually run it | dry run the sync first, then sync for real",
       "doe eerst een proefrun van de sync en synchroniseer dan echt")

# ---------------------------------------------------------------- pakket (archiver)
intent("pakket", "single", "pakket compress {dir}",
       "compress {dir} with pakket | make an archive of {dir} | pack {dir} into an archive",
       "comprimeer {dir} met pakket | maak een archief van {dir}")
intent("pakket", "single", "pakket compress --format zip --output {archive_name}.zip {dir}",
       "zip {dir} into {archive_name}.zip | make a zip file {archive_name}.zip of {dir}",
       "zip {dir} naar {archive_name}.zip")
intent("pakket", "single", "pakket compress --format 7z --level {level} --output {archive_name}.7z {dir}",
       "pack {dir} as 7z at level {level} into {archive_name}.7z | 7z archive {archive_name}.7z of {dir}, compression level {level}",
       "pak {dir} in als 7z met niveau {level} naar {archive_name}.7z")
intent("pakket", "single", "pakket compress --format 7z --ask-password --output {archive_name}.7z {dir}",
       "make a password-protected 7z of {dir} called {archive_name}.7z and ask me for the password | encrypt {dir} into {archive_name}.7z, prompt for the password",
       "maak een met wachtwoord beveiligde 7z {archive_name}.7z van {dir}, vraag om het wachtwoord")
intent("pakket", "single", "pakket compress --format tar.zst --exclude '{glob}' --output {archive_name}.tar.zst {dir}",
       "pack {dir} as tar.zst into {archive_name}.tar.zst, skipping {glob} | make {archive_name}.tar.zst from {dir} but leave out {glob}",
       "pak {dir} in als tar.zst naar {archive_name}.tar.zst zonder {glob}")
intent("pakket", "single", "pakket compress --separate --format zip {dir} {path}",
       "zip {dir} and {path} as separate archives | one zip per input for {dir} and {path}",
       "zip {dir} en {path} als losse archieven")
intent("pakket", "single", "pakket compress --format 7z --split {split} --output {archive_name}.7z {dir}",
       "pack {dir} into {archive_name}.7z split into {split} volumes | 7z of {dir} named {archive_name}.7z in parts of {split}",
       "pak {dir} in als {archive_name}.7z in delen van {split}")
intent("pakket", "single", "pakket compress --format zip --checksum sha256 --output {archive_name}.zip {dir}",
       "zip {dir} to {archive_name}.zip and write a sha256 checksum file too | make {archive_name}.zip of {dir} with a sha256 sum",
       "zip {dir} naar {archive_name}.zip met een sha256-controlebestand")
intent("pakket", "single", "pakket compress --dest {dir2} --name {archive_name} {dir}",
       "archive {dir} into the folder {dir2} named {archive_name} | compress {dir} and put the archive {archive_name} in {dir2}",
       "comprimeer {dir} en zet het archief {archive_name} in {dir2}")
intent("pakket", "single", "pakket encrypt --recipient {recipient} {path}",
       "encrypt {path} with age for the recipient {recipient} | age-encrypt {path} to {recipient}",
       "versleutel {path} met age voor {recipient}")
intent("pakket", "single", "pakket encrypt --ask-password {path}",
       "encrypt {path} with a passphrase I type | age-encrypt {path} with a password prompt",
       "versleutel {path} met een wachtwoord dat ik intyp")
intent("pakket", "single", "pakket extract {archive}",
       "extract {archive} | unpack {archive} next to it | open up {archive}",
       "pak {archive} uit | open {archive}")
intent("pakket", "single", "pakket extract --dest {dir2} {archive}",
       "extract {archive} into {dir2} | unpack {archive} to {dir2}",
       "pak {archive} uit naar {dir2}")
intent("pakket", "single", "pakket extract --overwrite skip --dest {dir2} {archive}",
       "unpack {archive} into {dir2} but keep files that already exist | extract {archive} to {dir2}, skip existing items",
       "pak {archive} uit naar {dir2} en sla bestaande bestanden over")
intent("pakket", "single", "pakket extract --ask-password {archive}",
       "extract the encrypted {archive} and ask me for the password | unpack {archive}, prompt for its password",
       "pak het versleutelde {archive} uit en vraag om het wachtwoord")
intent("pakket", "single", "pakket decrypt --identity {keyfile} {path}.age",
       "decrypt {path}.age with my age key {keyfile} | open {path}.age using the identity {keyfile}",
       "ontsleutel {path}.age met mijn sleutel {keyfile}")
intent("pakket", "safe", "pakket list {archive}",
       "what is inside {archive} | list the contents of {archive} with pakket | show files in {archive} without extracting",
       "wat zit er in {archive} | toon de inhoud van {archive}")
intent("pakket", "safe", "pakket list --json {archive}",
       "list {archive} contents as JSON | JSON listing of {archive}",
       "toon de inhoud van {archive} als JSON")
intent("pakket", "safe", "pakket test {archive}",
       "check that {archive} is not corrupt | test {archive} | verify the archive {archive}",
       "controleer of {archive} niet beschadigd is | test {archive}")
intent("pakket", "safe", "pakket formats",
       "which archive formats can pakket make | list supported archive formats",
       "welke archiefformaten ondersteunt pakket")
intent("pakket", "pipeline", "pakket test {archive} && pakket extract --dest {dir2} {archive}",
       "test {archive} and only extract it to {dir2} if it is fine | verify {archive} first, then unpack into {dir2}",
       "test {archive} en pak het alleen uit naar {dir2} als het goed is")
intent("pakket", "pipeline", "pakket list --json {archive} | jq -r '.[].name'",
       "print just the file names inside {archive} | names of the entries in {archive}, one per line",
       "geef alleen de bestandsnamen in {archive}")

# ---------------------------------------------------------------- rclone
intent("rclone", "safe", "rclone sync {dir} {remote} --dry-run",
       "show what syncing {dir} to {remote} would do, without changing anything | dry run a sync of {dir} to {remote}",
       "laat zien wat een sync van {dir} naar {remote} zou doen zonder iets te wijzigen")
intent("rclone", "single", "rclone sync {dir} {remote} --progress",
       "mirror {dir} to {remote} with progress | make {remote} an exact copy of {dir}, show progress",
       "spiegel {dir} naar {remote} met voortgang")
intent("rclone", "single", "rclone copy {dir} {remote} --progress",
       "copy {dir} to {remote} with a progress bar | upload {dir} to {remote}, skipping files already there",
       "kopieer {dir} naar {remote} met voortgang")
intent("rclone", "single", "rclone copy {remote} {dir2} --progress",
       "download {remote} into {dir2} | copy everything from {remote} to {dir2} with progress",
       "download {remote} naar {dir2}")
intent("rclone", "single", "rclone copy {dir} {remote} --transfers {transfers} --progress",
       "upload {dir} to {remote} with {transfers} parallel transfers | copy {dir} to {remote} using {transfers} transfers at once",
       "upload {dir} naar {remote} met {transfers} parallelle overdrachten")
intent("rclone", "single", "rclone copy {dir} {remote} --bwlimit {bw}",
       "copy {dir} to {remote} but limit bandwidth to {bw} | upload {dir} to {remote} capped at {bw}",
       "kopieer {dir} naar {remote} met een bandbreedtelimiet van {bw}")
intent("rclone", "single", "rclone copy {dir} {remote} --max-age {age}",
       "upload only files from {dir} changed in the last {age} to {remote} | copy recent files (newer than {age}) from {dir} to {remote}",
       "upload alleen bestanden uit {dir} van de laatste {age} naar {remote}")
intent("rclone", "single", "rclone copy {dir} {remote} --include '*.{ext}'",
       "copy only the .{ext} files from {dir} to {remote} | upload just {ext} files in {dir} to {remote}",
       "kopieer alleen de .{ext}-bestanden uit {dir} naar {remote}")
intent("rclone", "single", "rclone sync {dir} {remote} --exclude '{glob}' --progress",
       "sync {dir} to {remote} but skip {glob} | mirror {dir} to {remote}, excluding {glob}",
       "sync {dir} naar {remote} maar sla {glob} over")
intent("rclone", "single", "rclone move {dir} {remote} --progress",
       "move the files in {dir} to {remote} | upload {dir} to {remote} and delete them locally afterwards",
       "verplaats de bestanden in {dir} naar {remote}")
intent("rclone", "safe", "rclone move {dir} {remote} --dry-run",
       "what would moving {dir} to {remote} do | trial run of moving {dir} to {remote}",
       "wat zou het verplaatsen van {dir} naar {remote} doen")
intent("rclone", "safe", "rclone check {dir} {remote}",
       "check that {dir} and {remote} match | compare {dir} with {remote}",
       "controleer of {dir} en {remote} gelijk zijn")
intent("rclone", "safe", "rclone size {remote}",
       "how big is {remote} | total size of {remote}",
       "hoe groot is {remote}")
intent("rclone", "safe", "rclone lsd {remote}",
       "list the folders in {remote} | which directories are in {remote}",
       "toon de mappen in {remote}")
intent("rclone", "safe", "rclone ls {remote}",
       "list all files in {remote} with sizes | show every file in {remote}",
       "toon alle bestanden in {remote}")
intent("rclone", "safe", "rclone lsf {remote} --recursive --files-only",
       "list just the file names in {remote}, recursively | recursive file list of {remote}, no folders",
       "geef recursief alleen de bestandsnamen in {remote}")
intent("rclone", "safe", "rclone about {remote}",
       "how much space is left on {remote} | quota of {remote}",
       "hoeveel ruimte is er nog op {remote}")
intent("rclone", "safe", "rclone delete {remote} --min-age {age} --dry-run",
       "which files older than {age} would be deleted from {remote} | dry run deleting files older than {age} on {remote}",
       "welke bestanden ouder dan {age} zouden van {remote} verwijderd worden")
intent("rclone", "single", "rclone delete {remote} --min-age {age}",
       "delete files older than {age} from {remote} | remove everything older than {age} on {remote}",
       "verwijder bestanden ouder dan {age} van {remote}")
intent("rclone", "safe", "rclone purge {remote} --dry-run",
       "what would purging {remote} remove | dry run purging {remote}",
       "wat zou purge op {remote} verwijderen")
intent("rclone", "single", "rclone mkdir {remote}",
       "create the folder {remote} | make the directory {remote} in the cloud",
       "maak de map {remote} aan")
intent("rclone", "single", "rclone config",
       "set up a new rclone remote | open the rclone config wizard",
       "stel een nieuwe rclone-remote in")
intent("rclone", "single", "rclone bisync {dir} {remote} --resync --dry-run",
       "dry run the first two-way sync between {dir} and {remote} | preview an initial bisync of {dir} and {remote}",
       "proefrun van de eerste tweerichtingssync tussen {dir} en {remote}")
intent("rclone", "pipeline", "rclone sync {dir} {remote} --dry-run && rclone sync {dir} {remote} --progress",
       "dry run the sync of {dir} to {remote}, then do it for real | preview then mirror {dir} to {remote}",
       "doe eerst een proefrun van de sync van {dir} naar {remote} en daarna echt")
intent("rclone", "pipeline", "rclone lsf {remote} --recursive --files-only | wc -l",
       "how many files are in {remote} | count the files in {remote}",
       "hoeveel bestanden staan er in {remote}")
intent("rclone", "pipeline", "rclone lsf {remote} --recursive --files-only | grep -i '\\.{ext}$'",
       "list the .{ext} files in {remote} | which {ext} files are stored in {remote}",
       "welke .{ext}-bestanden staan er in {remote}")

# ---------------------------------------------------------------- ffmpeg
intent("ffmpeg", "single", "ffmpeg -i {video} -c:v libx264 -crf {crf} -c:a aac {stem}.mp4",
       "convert {video} to an H.264 mp4 at CRF {crf} named {stem}.mp4 | re-encode {video} as {stem}.mp4 with x264 quality {crf} and AAC audio",
       "zet {video} om naar een H.264-mp4 met CRF {crf} als {stem}.mp4")
intent("ffmpeg", "single", "ffmpeg -i {video} -vn -c:a copy {stem}.m4a",
       "extract the audio from {video} without re-encoding into {stem}.m4a | rip the audio track of {video} to {stem}.m4a, stream copy",
       "haal het geluid uit {video} zonder opnieuw te coderen naar {stem}.m4a")
intent("ffmpeg", "single", "ffmpeg -i {video} -vn -c:a libmp3lame -b:a {abr} {stem}.mp3",
       "turn {video} into an mp3 at {abr} called {stem}.mp3 | extract audio from {video} as {abr} mp3 to {stem}.mp3",
       "maak van {video} een mp3 van {abr} met de naam {stem}.mp3")
intent("ffmpeg", "single", "ffmpeg -ss {time} -t {dur} -i {video} -c copy {stem}-clip.mp4",
       "cut {dur} seconds from {video} starting at {time} without re-encoding into {stem}-clip.mp4 | trim {video}: start {time}, length {dur}s, stream copy, save as {stem}-clip.mp4",
       "knip {dur} seconden uit {video} vanaf {time} zonder hercodering naar {stem}-clip.mp4")
intent("ffmpeg", "single", "ffmpeg -i {video} -vf scale={width}:-2 {stem}-{width}.mp4",
       "resize {video} to {width} pixels wide keeping the aspect ratio, output {stem}-{width}.mp4 | scale {video} down to width {width} into {stem}-{width}.mp4",
       "schaal {video} naar {width} pixels breed met behoud van verhouding naar {stem}-{width}.mp4")
intent("ffmpeg", "single", "ffmpeg -i {video} -an -c:v copy {stem}-silent.mp4",
       "remove the sound from {video} into {stem}-silent.mp4 | mute {video} without re-encoding the video, save {stem}-silent.mp4",
       "haal het geluid weg uit {video} naar {stem}-silent.mp4")
intent("ffmpeg", "single", "ffmpeg -ss {time} -i {video} -frames:v 1 {stem}-thumb.jpg",
       "grab a single frame from {video} at {time} as {stem}-thumb.jpg | make a thumbnail {stem}-thumb.jpg of {video} at {time}",
       "pak één frame uit {video} op {time} als {stem}-thumb.jpg")
intent("ffmpeg", "single", "ffmpeg -i {video} -vf fps={fps},scale={width}:-1 {stem}.gif",
       "turn {video} into a gif at {fps} fps and {width} wide named {stem}.gif | make {stem}.gif from {video}, {fps} frames per second, width {width}",
       "maak van {video} een gif van {fps} fps en {width} breed als {stem}.gif")
intent("ffmpeg", "single", "ffmpeg -i {video} -r {fps} {stem}-{fps}fps.mp4",
       "change the frame rate of {video} to {fps} fps into {stem}-{fps}fps.mp4 | re-time {video} to {fps} fps as {stem}-{fps}fps.mp4",
       "verander de framerate van {video} naar {fps} fps als {stem}-{fps}fps.mp4")
intent("ffmpeg", "single", "ffmpeg -i {audio} -ar {rate} -ac 1 {stem}-mono.wav",
       "convert {audio} to mono WAV at {rate} Hz as {stem}-mono.wav | resample {audio} to {rate} Hz, one channel, {stem}-mono.wav",
       "zet {audio} om naar mono WAV op {rate} Hz als {stem}-mono.wav")
intent("ffmpeg", "single", "ffmpeg -i {audio} -c:a flac {stem}.flac",
       "convert {audio} to FLAC as {stem}.flac | make a lossless flac copy of {audio} named {stem}.flac",
       "zet {audio} om naar FLAC als {stem}.flac")
intent("ffmpeg", "single", "ffmpeg -i {video} -c:v libx265 -crf {crf} -preset slow -c:a copy {stem}-hevc.mp4",
       "shrink {video} with HEVC at CRF {crf}, slow preset, keep the audio, into {stem}-hevc.mp4 | compress {video} to H.265 quality {crf}, audio copied, output {stem}-hevc.mp4",
       "verklein {video} met HEVC op CRF {crf}, audio ongewijzigd, naar {stem}-hevc.mp4")
intent("ffmpeg", "single", "ffmpeg -hide_banner -i {video}",
       "show the streams and codecs of {video} | what format is {video}, quietly",
       "toon de streams en codecs van {video}")
intent("ffmpeg", "single", "ffmpeg -y -i {video} -c copy {stem}.mkv",
       "remux {video} into {stem}.mkv without re-encoding, overwrite if it exists | change the container of {video} to mkv, call it {stem}.mkv",
       "zet {video} zonder hercodering om naar {stem}.mkv en overschrijf als het bestaat")
intent("ffmpeg", "single", "ffmpeg -i {video} -af loudnorm {stem}-norm.mp4",
       "normalize the loudness of {video} into {stem}-norm.mp4 | even out the audio volume of {video} into {stem}-norm.mp4",
       "normaliseer het volume van {video} naar {stem}-norm.mp4")
intent("ffmpeg", "pipeline", "fd -e mov -x ffmpeg -i {{}} -c:v libx264 -crf {crf} {{.}}.mp4",
       "convert every .mov under here to mp4 at CRF {crf} | batch re-encode all mov files to H.264 mp4, quality {crf}",
       "zet alle .mov-bestanden hier om naar mp4 met CRF {crf}")

# ---------------------------------------------------------------- git
intent("git", "safe", "git status",
       "what changed in my repo | show git status",
       "wat is er veranderd in mijn repo")
intent("git", "safe", "git status --short",
       "short git status | compact list of changed files",
       "korte git-status")
intent("git", "safe", "git log --oneline -n {n}",
       "show the last {n} commits on one line each | last {n} commits, compact",
       "toon de laatste {n} commits op één regel")
intent("git", "safe", "git log --oneline --graph --all",
       "draw the commit graph for all branches | show a compact graph of every branch",
       "teken de commitgrafiek van alle branches")
intent("git", "safe", "git log --author={author} --since='{since}' --oneline",
       "commits by {author} since {since} | what did {author} commit since {since}",
       "commits van {author} sinds {since}")
intent("git", "safe", "git log --follow --oneline -- {file}",
       "history of {file} including renames | which commits touched {file}",
       "geschiedenis van {file}, ook na hernoemen")
intent("git", "safe", "git diff --stat",
       "summary of unstaged changes per file | diff stat of my working tree",
       "samenvatting van niet-gestagede wijzigingen")
intent("git", "safe", "git diff --cached",
       "show what is staged | diff of the staged changes",
       "toon wat er gestaged is")
intent("git", "safe", "git diff {ref} --name-only",
       "which files changed since {ref} | names of files different from {ref}",
       "welke bestanden zijn veranderd sinds {ref}")
intent("git", "single", "git add {file}",
       "stage {file} | add {file} to the next commit",
       "stage {file}")
intent("git", "single", "git commit -m '{commit_msg}'",
       "commit with the message \"{commit_msg}\" | commit the staged changes: {commit_msg}",
       "commit met het bericht \"{commit_msg}\"")
intent("git", "single", "git commit --amend --no-edit",
       "add the staged changes to the last commit without changing its message | amend the previous commit, same message",
       "voeg de gestagede wijzigingen toe aan de laatste commit zonder het bericht te wijzigen")
intent("git", "safe", "git push --dry-run origin {branch}",
       "show what pushing {branch} to origin would do | dry run a push of {branch}",
       "laat zien wat pushen van {branch} naar origin zou doen")
intent("git", "single", "git push -u origin {branch}",
       "push {branch} to origin and set the upstream | publish the branch {branch}",
       "push {branch} naar origin en stel upstream in")
intent("git", "single", "git push --force-with-lease origin {branch}",
       "force push {branch} safely, only if nobody else pushed | overwrite the remote {branch} with lease",
       "force-push {branch} veilig")
intent("git", "single", "git pull --rebase",
       "pull and rebase my commits on top | update the branch with rebase instead of a merge",
       "pull met rebase")
intent("git", "single", "git fetch --prune",
       "fetch from the remote and drop deleted branches | update remote refs and prune",
       "fetch en ruim verwijderde branches op")
intent("git", "single", "git switch -c {branch}",
       "create and switch to a new branch {branch} | start a branch called {branch}",
       "maak een nieuwe branch {branch} en ga erheen")
intent("git", "single", "git switch {branch}",
       "switch to the branch {branch} | go to {branch}",
       "ga naar de branch {branch}")
intent("git", "single", "git branch -d {branch}",
       "delete the merged branch {branch} | remove local branch {branch}",
       "verwijder de branch {branch}")
intent("git", "safe", "git branch --all",
       "list all branches, local and remote | which branches exist",
       "toon alle branches, lokaal en remote")
intent("git", "single", "git stash push -m '{commit_msg}'",
       "stash my changes with the note \"{commit_msg}\" | put my work aside in a stash called {commit_msg}",
       "stash mijn wijzigingen met de notitie \"{commit_msg}\"")
intent("git", "safe", "git stash list",
       "list my stashes | which stashes do I have",
       "toon mijn stashes")
intent("git", "single", "git stash pop",
       "bring back the last stash | apply and drop the latest stash",
       "haal de laatste stash terug")
intent("git", "safe", "git clean -nd",
       "which untracked files and folders would git clean delete | dry run git clean including directories",
       "welke ongevolgde bestanden en mappen zou git clean verwijderen")
intent("git", "single", "git clean -fd",
       "delete all untracked files and folders | remove untracked stuff from the repo",
       "verwijder alle ongevolgde bestanden en mappen")
intent("git", "single", "git restore --staged {file}",
       "unstage {file} | take {file} out of the staging area",
       "haal {file} uit de staging")
intent("git", "single", "git restore {file}",
       "throw away my changes to {file} | reset {file} to the last commit",
       "gooi mijn wijzigingen in {file} weg")
intent("git", "single", "git reset --soft HEAD~1",
       "undo the last commit but keep the changes staged | uncommit the last commit softly",
       "maak de laatste commit ongedaan maar houd de wijzigingen")
intent("git", "single", "git tag -a {tag} -m 'Release {tag}'",
       "create an annotated tag {tag} | tag this commit as {tag} with a release message",
       "maak een geannoteerde tag {tag}")
intent("git", "single", "git push origin {tag}",
       "push the tag {tag} | publish tag {tag} to origin",
       "push de tag {tag}")
intent("git", "single", "git cherry-pick {sha}",
       "apply commit {sha} onto this branch | cherry pick {sha}",
       "pas commit {sha} toe op deze branch")
intent("git", "safe", "git blame -L {range} {file}",
       "who wrote lines {range} of {file} | blame lines {range} in {file}",
       "wie schreef regels {range} van {file}")
intent("git", "safe", "git grep -n '{pattern}'",
       "find {pattern} in the tracked files with line numbers | git grep for {pattern}",
       "zoek {pattern} in de gevolgde bestanden met regelnummers")
intent("git", "single", "git worktree add ../{stem} {branch}",
       "check out {branch} in a separate worktree at ../{stem} | add a worktree for {branch} in ../{stem}",
       "maak een worktree voor {branch} in ../{stem}")
intent("git", "single", "git clone --depth 1 https://github.com/{stem}/{stem}.git",
       "shallow clone github.com/{stem}/{stem} | clone {stem}/{stem} with only the latest commit",
       "maak een ondiepe kloon van github.com/{stem}/{stem}")
intent("git", "safe", "git -C {dir} status --short",
       "git status of the repo in {dir}, short | what changed in {dir} without cd-ing there",
       "korte git-status van de repo in {dir}")
intent("git", "safe", "git -C {dir} log --oneline -n {n}",
       "last {n} commits of the repo in {dir} | show {n} commits of {dir} without changing directory",
       "laatste {n} commits van de repo in {dir}")
intent("git", "pipeline", "git add --all && git commit -m '{commit_msg}' && git push",
       "stage everything, commit as \"{commit_msg}\" and push | commit all changes with message {commit_msg} and push them",
       "stage alles, commit als \"{commit_msg}\" en push")
intent("git", "pipeline", "git diff --name-only | xargs rg -n '{pattern}'",
       "search the changed files for {pattern} | find {pattern} in the files I modified",
       "zoek {pattern} in de gewijzigde bestanden")
intent("git", "pipeline", "git clean -nd && git clean -fd",
       "show what git clean would delete, then delete it | preview and then remove untracked files and folders",
       "toon wat git clean zou verwijderen en verwijder het daarna")

# ---------------------------------------------------------------- tar
intent("tar", "single", "tar -czf {archive_name}.tar.gz {dir}",
       "make a gzipped tarball {archive_name}.tar.gz of {dir} with tar | tar and gzip {dir} into {archive_name}.tar.gz",
       "maak met tar een gzip-tarball {archive_name}.tar.gz van {dir}")
intent("tar", "single", "tar -cJf {archive_name}.tar.xz {dir}",
       "tar {dir} into an xz-compressed {archive_name}.tar.xz | create {archive_name}.tar.xz from {dir} using tar with xz",
       "maak met tar een xz-archief {archive_name}.tar.xz van {dir}")
intent("tar", "single", "tar -cjf {archive_name}.tar.bz2 {dir}",
       "tar {dir} with bzip2 into {archive_name}.tar.bz2 | make a bz2 tarball {archive_name}.tar.bz2 of {dir}",
       "maak met tar een bzip2-archief {archive_name}.tar.bz2 van {dir}")
intent("tar", "single", "tar -czf {archive_name}.tar.gz --exclude '{glob}' {dir}",
       "tar.gz {dir} into {archive_name}.tar.gz with tar, leaving out {glob} | tar up {dir} without {glob} as {archive_name}.tar.gz",
       "maak met tar {archive_name}.tar.gz van {dir} zonder {glob}")
intent("tar", "single", "tar -czf {archive_name}.tar.gz -C {dir} .",
       "tar the contents of {dir} (not the folder itself) into {archive_name}.tar.gz | gzip tarball {archive_name}.tar.gz of what is inside {dir}",
       "maak met tar een archief van de inhoud van {dir} als {archive_name}.tar.gz")
intent("tar", "single", "tar -xzf {tarball}",
       "untar {tarball} here | extract {tarball} with tar",
       "pak {tarball} hier uit met tar")
intent("tar", "single", "tar -xzf {tarball} -C {dir2}",
       "untar {tarball} into {dir2} | extract {tarball} to {dir2} with tar",
       "pak {tarball} met tar uit naar {dir2}")
intent("tar", "single", "tar -xzf {tarball} --strip-components {strip} -C {dir2}",
       "extract {tarball} into {dir2} dropping the top {strip} folder levels | untar {tarball} to {dir2}, strip {strip} path components",
       "pak {tarball} uit naar {dir2} zonder de bovenste {strip} mapniveaus")
intent("tar", "safe", "tar -tzf {tarball}",
       "list what is in {tarball} using tar | show the files in the tarball {tarball}",
       "toon met tar wat er in {tarball} zit")
intent("tar", "single", "tar -xvzf {tarball}",
       "untar {tarball} and print every file | extract {tarball} verbosely with tar",
       "pak {tarball} uit met tar en toon elk bestand")
intent("tar", "pipeline", "tar -tzf {tarball} | wc -l",
       "how many files are in {tarball} | count the entries of the tarball {tarball}",
       "hoeveel bestanden zitten er in {tarball}")
intent("tar", "pipeline", "tar -tzf {tarball} | grep -i '{pattern}'",
       "is there anything matching {pattern} in {tarball} | list files in {tarball} whose name contains {pattern}",
       "staat er iets met {pattern} in {tarball}")

# ---------------------------------------------------------------- fd / rg
intent("fd", "single", "fd -e {ext}",
       "find all .{ext} files here | list every {ext} file under this folder | which files end in .{ext}",
       "vind alle .{ext}-bestanden hier | welke bestanden eindigen op .{ext}")
intent("fd", "single", "fd -e {ext} . {dir}",
       "find all .{ext} files in {dir} | list {ext} files under {dir}",
       "vind alle .{ext}-bestanden in {dir}")
intent("fd", "single", "fd -H -t f '{pattern}'",
       "find files named like {pattern}, including hidden ones | search file names for {pattern}, show hidden files too",
       "zoek bestandsnamen met {pattern}, ook verborgen")
intent("fd", "single", "fd -t d {pattern}",
       "find directories whose name matches {pattern} | which folders are called {pattern}",
       "vind mappen met {pattern} in de naam")
intent("fd", "single", "fd -t f --changed-within {age}",
       "files changed in the last {age} | which files were modified within {age}",
       "bestanden die in de laatste {age} zijn gewijzigd")
intent("fd", "single", "fd -e {ext} -E node_modules",
       "find .{ext} files but skip node_modules | list {ext} files excluding node_modules",
       "vind .{ext}-bestanden maar sla node_modules over")
intent("fd", "single", "fd -d {depth} -t d",
       "list folders at most {depth} levels deep | directories up to depth {depth}",
       "toon mappen tot {depth} niveaus diep")
intent("fd", "single", "fd -t f -S +{size}",
       "find files bigger than {size} | which files are larger than {size}",
       "vind bestanden groter dan {size}")
intent("fd", "single", "fd -g '{glob}'",
       "find files matching the glob {glob} | glob search for {glob}",
       "vind bestanden die passen op {glob}")
intent("fd", "single", "fd -I -H -e {ext}",
       "find .{ext} files including ignored and hidden ones | search all {ext} files, don't respect .gitignore",
       "vind alle .{ext}-bestanden, ook genegeerde en verborgen")
intent("fd", "single", "fd -e {ext} -x wc -l",
       "count lines in every .{ext} file | run wc -l on each {ext} file",
       "tel de regels in elk .{ext}-bestand")
intent("rg", "single", "rg '{pattern}'",
       "search for {pattern} in this project | grep the code for {pattern} | where does {pattern} appear",
       "zoek naar {pattern} in dit project | waar komt {pattern} voor")
intent("rg", "single", "rg -i '{pattern}' {dir}",
       "case-insensitive search for {pattern} in {dir} | find {pattern} in {dir}, ignore case",
       "zoek {pattern} in {dir} zonder op hoofdletters te letten")
intent("rg", "single", "rg -l '{pattern}'",
       "which files contain {pattern} | only list the file names that mention {pattern}",
       "welke bestanden bevatten {pattern}")
intent("rg", "single", "rg -c '{pattern}'",
       "count {pattern} matches per file | how often does {pattern} appear in each file",
       "tel per bestand hoe vaak {pattern} voorkomt")
intent("rg", "single", "rg -t {rgtype} '{pattern}'",
       "search {pattern} only in {rgtype} files | find {pattern} in the {rgtype} sources",
       "zoek {pattern} alleen in {rgtype}-bestanden")
intent("rg", "single", "rg -t {rgtype} '{pattern}'",
       "search for {pattern} in all {rgtype} files | find {pattern} in my {rgtype} code | where does {pattern} appear in the {rgtype} sources",
       "zoek naar {pattern} in alle {rgtype}-bestanden | waar staat {pattern} in de {rgtype}-code")
intent("fd", "single", "fd -e {langext}",
       "find all {langext} files | list every {langext} file here | which {langext} files are in this folder",
       "vind alle {langext}-bestanden | welke {langext}-bestanden staan hier")
intent("rg", "pipeline", "fd -e {langext} | xargs rg -l '{pattern}'",
       "which {langext} files mention {pattern} | list the {langext} files that contain {pattern}",
       "welke {langext}-bestanden bevatten {pattern}")
intent("rg", "single", "rg -w '{pattern}'",
       "search for {pattern} as a whole word | match the word {pattern} exactly",
       "zoek {pattern} als heel woord")
intent("rg", "single", "rg -F '{phrase}'",
       "search for the literal text \"{phrase}\" | find the exact string {phrase}, no regex",
       "zoek de letterlijke tekst \"{phrase}\"")
intent("rg", "single", "rg -C {num} '{pattern}'",
       "show {pattern} matches with {num} lines of context | search {pattern} and include {num} lines around each hit",
       "zoek {pattern} met {num} regels context")
intent("rg", "single", "rg --hidden -g '!.git' '{pattern}'",
       "search {pattern} in hidden files too, but not .git | include dotfiles in the search for {pattern}",
       "zoek {pattern} ook in verborgen bestanden, behalve .git")
intent("rg", "single", "rg -g '*.{ext}' '{pattern}'",
       "search {pattern} only in .{ext} files | find {pattern} in files ending .{ext}",
       "zoek {pattern} alleen in .{ext}-bestanden")
intent("rg", "single", "rg -n -i '{pattern}' {file}",
       "find {pattern} in {file} with line numbers, any case | where in {file} is {pattern}",
       "waar in {file} staat {pattern}")
intent("rg", "single", "rg --files -g '*.{ext}'",
       "list the .{ext} files ripgrep would search | file list of {ext} files respecting gitignore, with rg",
       "toon met rg de .{ext}-bestanden die doorzocht worden")
intent("rg", "pipeline", "fd -e {ext} | xargs rg -l '{pattern}'",
       "find .{ext} files and list those that contain {pattern} | which {ext} files mention {pattern}",
       "welke .{ext}-bestanden bevatten {pattern}")
intent("rg", "pipeline", "fd -e {ext} -0 | xargs -0 rg -n '{pattern}'",
       "search {pattern} in all .{ext} files, safe for odd file names | null-separated fd to rg for {pattern} in {ext} files",
       "zoek {pattern} in alle .{ext}-bestanden, veilig voor rare bestandsnamen")
intent("rg", "pipeline", "rg -l '{pattern}' | wc -l",
       "how many files contain {pattern} | count files mentioning {pattern}",
       "hoeveel bestanden bevatten {pattern}")
intent("rg", "pipeline", "rg -c '{pattern}' | sort -t: -k2 -n -r | head -n {limit}",
       "the {limit} files with the most {pattern} hits | top {limit} files by {pattern} count",
       "de {limit} bestanden met de meeste {pattern}-treffers")
intent("rg", "pipeline", "rg -o -N '{pattern}' | sort | uniq -c",
       "count each distinct match of {pattern} | how many times each exact {pattern} match occurs",
       "tel elke unieke treffer van {pattern}")
intent("rg", "pipeline", "fd -t f --changed-within {age} | xargs rg -l '{pattern}'",
       "files changed in the last {age} that mention {pattern} | among recently edited files ({age}), which contain {pattern}",
       "bestanden van de laatste {age} waarin {pattern} staat")
intent("rg", "pipeline", "fd -e log -x rg -c ERROR",
       "count ERROR lines in every log file | how many errors per .log file",
       "tel de ERROR-regels in elk logbestand")
intent("rg", "pipeline", "fd -e md . {dir} | xargs rg -il '{pattern}'",
       "which markdown files in {dir} mention {pattern}, any case | search the md docs in {dir} for {pattern}",
       "welke markdown-bestanden in {dir} noemen {pattern}")

# ---------------------------------------------------------------- hard negatives: similar asks, different tools
intent("tar", "negative", "tar -tzf {tarball}",
       "use tar, not pakket, to list {tarball} | with plain tar: what files are in {tarball}",
       "gebruik tar, niet pakket, om {tarball} te tonen")
intent("pakket", "negative", "pakket list {tarball}",
       "use pakket, not tar, to list {tarball} | with pakket show what is in {tarball}",
       "gebruik pakket, niet tar, om de inhoud van {tarball} te tonen")
intent("pakket", "negative", "pakket compress --format tar.gz --output {archive_name}.tar.gz {dir}",
       "make {archive_name}.tar.gz of {dir} with pakket | pakket: tar.gz of {dir} named {archive_name}.tar.gz",
       "maak met pakket {archive_name}.tar.gz van {dir}")
intent("skyhold", "negative", "skyhold restore {path} --to {dir2}",
       "get {path} back from my encrypted vault into {dir2} (not a plain rclone copy) | vault restore of {path} to {dir2}",
       "haal {path} terug uit mijn versleutelde kluis naar {dir2}")
intent("rclone", "negative", "rclone copy {remote} {dir2} --progress",
       "plain rclone download of {remote} to {dir2}, no vault | copy the cloud folder {remote} into {dir2} directly with rclone",
       "gewone rclone-download van {remote} naar {dir2}, geen kluis")
intent("skyhold", "negative", "skyhold verify",
       "check my vault backup, not an rclone check | is the skyhold copy in the cloud healthy",
       "controleer mijn kluis-back-up, geen rclone check")
intent("rclone", "negative", "rclone check {dir} {remote}",
       "compare the folder {dir} with {remote} using rclone, not the vault | rclone: do {dir} and {remote} have the same files",
       "vergelijk {dir} met {remote} via rclone, niet de kluis")
intent("fd", "negative", "fd {pattern}",
       "find files whose NAME contains {pattern} | search file names (not contents) for {pattern}",
       "zoek bestanden met {pattern} in de NAAM")
intent("rg", "negative", "rg -l '{pattern}'",
       "find files whose CONTENTS contain {pattern} | search inside files (not names) for {pattern}",
       "zoek bestanden met {pattern} in de INHOUD")
intent("fd", "negative", "fd -e {ext}",
       "list files by extension .{ext} (file search, not text search) | fd for the {ext} extension",
       "zoek bestanden op extensie .{ext}")
intent("rg", "negative", "rg -t {rgtype} '{pattern}'",
       "text search inside {rgtype} files for {pattern} (rg file type, not fd extension) | grep {rgtype} sources for {pattern}",
       "zoek tekst {pattern} in {rgtype}-bestanden met rg")
intent("text", "negative", "text ls {query}",
       "search my NOTES for {query}, not my music | find {query} among my textarea notes",
       "zoek in mijn NOTITIES naar {query}, niet in muziek")
intent("needle", "negative", "needle list --search '{query}'",
       "search my MUSIC library for {query}, not my notes | find songs matching {query}",
       "zoek in mijn MUZIEK naar {query}, niet in notities")
intent("needle", "negative", "needle status --json",
       "what is the music player doing, as JSON (not skyhold) | needle's status in JSON",
       "wat doet de muziekspeler, in JSON (niet skyhold)")
intent("skyhold", "negative", "skyhold status --json",
       "backup vault status in JSON (not the music player) | skyhold's status as JSON",
       "status van de back-upkluis in JSON (niet de muziekspeler)")
intent("container", "negative", "container here {image} sh",
       "run {image} inside this terminal without starting the container service (here, not run) | a here VM of {image}, no system start needed",
       "draai {image} in deze terminal zonder de containerservice te starten")
intent("container", "negative", "container run --rm -it {image} sh",
       "run {image} through the container service (run, not here) | normal container run of {image}, interactive, removed after",
       "draai {image} via de containerservice (run, niet here)")
intent("text", "negative", "text sync --dry-run",
       "preview the NOTES sync (not rclone) | dry run of my textarea sync, not a cloud copy",
       "proefrun van de NOTITIE-sync (niet rclone)")
intent("rclone", "negative", "rclone sync {dir} {remote} --dry-run",
       "preview the CLOUD sync of {dir} to {remote} (rclone, not my notes) | dry run rclone sync of {dir} to {remote}",
       "proefrun van de CLOUD-sync van {dir} naar {remote} (rclone)")
intent("git", "negative", "git clean -nd",
       "preview removing untracked files from the git repo (git, not fd) | dry run deleting untracked files and folders in git",
       "proefrun van het verwijderen van ongevolgde bestanden in git")
intent("git", "negative", "git grep -n '{pattern}'",
       "search {pattern} only in files git tracks (git grep, not rg) | git's own grep for {pattern}",
       "zoek {pattern} alleen in bestanden die git volgt")



def extra_pools(rng):
    """More train-side values, so the model learns to copy names from the request rather than recall them.
    The test side of every pool stays the original held-out quarter (build_dataset removes any overlap)."""
    words = """alpha atlas aurora beacon birch canyon cedar comet coral delta dune ember falcon fern fjord garnet
    harbor hazel indigo iris juniper kelp lagoon larch lotus maple meadow mesa nova oak onyx orbit pebble pine
    prism quartz raven reef ridge river saffron sage sierra spruce summit tango tundra umber valley violet willow
    zephyr budget invoices recipes travel scans lectures clients design mockups exports reports drafts samples
    fixtures metrics posters slides songs stems mixes vlogs interviews receipts payroll""".split()
    exts = ["txt", "html", "csv", "xml", "kt", "java", "c", "h", "cpp", "rb", "php", "lua", "sql", "ini", "log",
            "tsx", "jsx", "vue", "zig", "dart", "proto", "graphql", "scss", "lock", "env", "pdf", "svg", "png"]
    artists = ["Radiohead", "Bjork", "Aphex Twin", "Burial", "Portishead", "Massive Attack", "Sade", "Prince",
               "Stevie Wonder", "Fela Kuti", "Erykah Badu", "J Dilla", "Madlib", "Four Tet", "Jamie xx", "Caribou",
               "Little Simz", "Sault", "Tame Impala", "Air", "Moderat", "Kraftwerk", "Herbie Hancock",
               "John Coltrane", "Alice Coltrane", "Thelonious Monk", "Esperanza Spalding", "Tom Misch", "Rosalia",
               "Stromae", "Anderson Paak", "Solange", "Frank Ocean", "Mac DeMarco", "Kiasmos", "Jon Hopkins"]
    W = lambda: rng.choice(words)
    out = {
        "stem": {f"{W()}-{W()}" for _ in range(80)} | set(words),
        "archive_name": {f"{W()}-{rng.randint(2019, 2026)}" for _ in range(60)} | set(words),
        "ext": set(exts),
        "dir": {f"~/{W()}/{W()}" for _ in range(60)} | {f"./{W()}" for _ in range(20)},
        "dir2": {f"~/{W()}-out" for _ in range(30)} | {f"/tmp/{W()}" for _ in range(30)},
        "path": {f"~/{W()}/{W()}.{rng.choice(exts)}" for _ in range(40)} | {f"~/{W()}/{W()}" for _ in range(30)},
        "remote": {f"{rng.choice(['b2', 's3', 'gdrive', 'dropbox', 'onedrive', 'box', 'mega'])}:{W()}/{W()}"
                   for _ in range(60)},
        "rname": set(words[:40]),
        "rclone_remote": {f"{rng.choice(['b2', 's3', 'gdrive', 'onedrive'])}:{W()}-vault" for _ in range(30)},
        "video": {f"{W()}.{rng.choice(['mp4', 'mov', 'mkv', 'webm', 'avi'])}" for _ in range(60)},
        "audio": {f"{W()}.{rng.choice(['wav', 'flac', 'mp3', 'm4a', 'ogg', 'aiff'])}" for _ in range(50)},
        "archive": {f"{W()}.{rng.choice(['7z', 'zip', 'tar.gz', 'tar.xz', 'tar.zst', 'rar'])}" for _ in range(60)},
        "tarball": {f"{W()}.tar.gz" for _ in range(40)},
        "pattern": {w.upper() for w in words[:20]} | {f"{W()}_{W()}" for _ in range(30)},
        "artist": set(artists),
        "album": {f"{W().title()} {W().title()}" for _ in range(30)},
        "genre": {"Funk", "Reggae", "Techno", "Folk", "Metal", "Afrobeat", "Disco", "Trip-Hop"},  # one word: --genre {genre} is unquoted
        "music_dir": {f"~/Music/{W()}" for _ in range(30)},
        "cname": set(words[:50]),
        "vname": {f"{W()}-data" for _ in range(25)},
        "netname": set(words[20:45]),
        "branch": {f"{rng.choice(['feature', 'fix', 'chore', 'docs'])}/{W()}-{W()}" for _ in range(50)},
        "notetitle": {f"{W().title()} notes" for _ in range(30)} | {f"{W().title()} plan" for _ in range(20)},
        "query": set(words),
        "file": {f"src/{W()}.{rng.choice(['ts', 'go', 'py', 'rs', 'js'])}" for _ in range(40)},
        "commit_msg": {f"{rng.choice(['Fix', 'Add', 'Remove', 'Rename', 'Speed up', 'Document'])} {W()} {W()}"
                       for _ in range(50)},
        "author": set(words[:25]),
        "glob": {f"*.{e}" for e in exts},
        "image": {"rockylinux:9", "archlinux", "busybox", "rust:1.90", "mysql:9", "httpd", "caddy", "ollama/ollama"},
        "keyfile": {f"~/.age/{W()}.txt" for _ in range(15)},
        "vault": {f"~/Obsidian/{W().title()}" for _ in range(15)},
        "graph": {f"~/Logseq/{W()}" for _ in range(10)},
        "port": {str(p) for p in rng.sample(range(1024, 65535), 40)},
        "limit": {str(n) for n in range(2, 101)},
        "n": {str(n) for n in range(1, 61)},
        "idx": {str(n) for n in range(1, 40)},
        "seconds": {str(n) for n in range(5, 600, 5)},
        "vol": {str(n) for n in range(5, 101, 5)},
        "crf": {str(n) for n in range(14, 35)},
        "width": {str(w) for w in (320, 360, 540, 800, 960, 1024, 1080, 1600, 2560)},
        "fps": {str(f) for f in (5, 8, 10, 20, 25, 48, 50)},
        "sha": {"".join(rng.choice("0123456789abcdef") for _ in range(7)) for _ in range(40)},
        "tag": {f"v{rng.randint(0, 5)}.{rng.randint(0, 20)}.{rng.randint(0, 9)}" for _ in range(40)},
    }
    return {k: sorted(v) for k, v in out.items()}
