# Challenge `Pickles in a seri(al)ous race` writeup

- **Vulnerability:** What type of vulnerability is being exploited

  Unsafe deserialization (Pickle RCE) coding Vulnerability - the server uses `pickle.loads()` on user controlled data

- **Where:** Where is the vulnerability present

  In the <ins>Classy note read path</ins>, inside:
  `note = pickle.loads(note_content)`

- **Impact:** What results of exploiting this vulnerability

  Allows **remote command execution** on the server and reading the flag and pottentionally worst commands

---

## Steps to reproduce

1. Prepare a malicious pickle payload that executes a command (to find the flag: `grep -ir 'SSof{' /home`)

2.1. Start Thread A:
  - Select CLASSY mode
  - Choose “Read note”
  - Stop right before entering note_name.

2.2 Start Thread B:
  - Select FREE mode
  - Choose “Write note”
  - Write the malicious pickle payload to a note with the same name (e.g., "attack").

3. When Thread B finishes writing, Thread A sends the note name

4. CLASSY mode loads the file using `pickle.loads()`, which executes the payload

5. The problem is we were able to execute the command outputing the flag 

---

[(POC)](pickles_inseri(al)ous_race.py)